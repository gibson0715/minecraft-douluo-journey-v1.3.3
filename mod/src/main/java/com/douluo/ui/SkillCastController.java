package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import java.util.*;

import static com.douluo.ui.CombatEvents.*;

/** Caster and geometry are snapshotted on acceptance. Each direct hit has exactly one owner. */
final class SkillCastController {
    private static final List<SkillCastController> CASTS=new ArrayList<>();
    final Fighter f;
    final ServerPlayerEntity caster;
    final ServerWorld world;
    final CombatBook.Skill skill;
    final int code, start, attr, chain;
    final double scale;
    final StrikeArea path;
    final boolean form;
    final Vec3d aim;
    private int next;
    private boolean triggered;
    private UUID primary;
    private final Set<UUID> debuffed=new HashSet<>();
    private float direction;
    private StrikeArea swept;

    static SkillCastController prepare(Fighter f,CombatBook.Skill skill){
        var g=skill.geometry();
        boolean trueBody=skill.slot()==7;
        if(f.wid==16 && g.shape().equals("突") && inForm(f.player))
            g=new CombatBook.Area("突",g.radius(),g.reach(),g.halfWidth(),g.length()+2,g.angleDeg(),g.jumpRadius());
        StrikeArea path=StrikeArea.snapshot(f.player,g,StrikeArea.supportsAtImpact(f.wid*100+skill.slot()));
        // V1.4.0：武魂真身是自身状态技，绝不能因为「前方有墙 / 空间不够 / 准星没有目标」而施放失败。
        if(!trueBody && (g.shape().equals("锁") || g.shape().equals("链")) && path.locked()==null){
            message(f.player,"§7准星附近没有可见目标");return null;
        }
        // V1.4.0：突进在贴墙/台阶/悬崖边改为「尽可能前进并原地完成后续判定」，不再以「前方空间不足」拒绝施放。
        return new SkillCastController(f,skill,path);
    }
    private SkillCastController(Fighter f,CombatBook.Skill skill,StrikeArea path){
        this.f=f;this.skill=skill;this.path=path;this.caster=f.player;this.world=caster.getServerWorld();
        this.code=f.wid*100+skill.slot(); this.form=inForm(caster);
        start=f.now();
        chain=Fighter.nextChain(start-f.lastCast,f.lastSlot,skill.slot(),f.chain);
        scale=f.multiplier(chain);direction=caster.getYaw();
        aim=caster.getRotationVec(1).normalize();
        attr=skill.slot()>9?0:RingMeta.ringAttr(caster.getScoreboard(),caster,skill.slot());
    }
    static void start(SkillCastController c) { CASTS.add(c); }
    static void clear(){CASTS.clear();}
    static void cancel(ServerPlayerEntity p){ CASTS.removeIf(c->c.caster==p); }
    static void tick(){
        for(SkillCastController c:List.copyOf(CASTS)){
            if(!c.step())CASTS.remove(c);
        }
    }
    private boolean step(){
        if(caster.isRemoved() || !caster.isAlive() || caster.getWorld()!=world || fighter(caster)!=f
                || !f.active() || (skill.slot()==7 && !seventhRing(caster)))return false;
        int elapsed=f.now()-start;
        CombatBook.Budget d=skill.damage();
        if(elapsed<skill.startupTicks()+next*d.intervalTicks())return true;
        boolean initial=next==0;
        if(initial){
            if(caster.squaredDistanceTo(path.origin())>64)return false;
            if(skill.slot()==7)transform(caster,f.wid);
            if(path.area().shape().equals("突")){
                Vec3d dest=path.end();
                if(code==1605){
                    var first=path.hits(caster,1);
                    if(!first.isEmpty())dest=path.origin().add(path.forward().multiply(Math.min(dest.distanceTo(path.origin()),
                            first.get(0).getPos().distanceTo(path.origin())+1.5)));
                }
                Vec3d actual=SkillEffects.travel(caster,dest);
                double along=MathHelper.clamp(actual.subtract(path.origin()).dotProduct(path.forward()),0,path.end().distanceTo(path.origin()));
                swept=new StrikeArea(path.area(),path.origin(),path.eye(),path.origin().add(path.forward().multiply(along)),path.forward(),null);
            }
            SkillEffects.activate(this);
            if(d.hits()==0 && attr>0){f.savedElement=attr;f.saveUntil=f.now()+100;}
        }
        StrikeArea active=swept==null?path:swept;
        if(!initial && (code==103 || code==206)){
            direction+=MathHelper.clamp(MathHelper.wrapDegrees(caster.getYaw()-direction),code==103?-45:-10,code==103?45:10);
            active=new StrikeArea(path.area(),path.origin(),path.eye(),path.end(),StrikeArea.flatFromYaw(direction),path.locked());
        }
        int cap=skill.targetCap()+(form && code==202?1:0);
        List<LivingEntity> targets=(d.hits()>0||code==1602)?active.hits(caster,cap):List.of();
        if(!initial && primary!=null && (code==506 || code==1603 || code==1608 || code==909)){
            UUID locked=primary;
            if(targets.stream().noneMatch(e->e.getUuid().equals(locked)) && !targets.isEmpty() && code!=506)targets=List.of();
            else if(targets.size()>1)targets.sort(Comparator.comparingInt(e->e.getUuid().equals(locked)?0:1));
        }
        if(initial && !targets.isEmpty())primary=targets.get(0).getUuid();
        double echo=initial?skill.echo()*scale:0;
        LivingEntity bolt=null;
        if(echo>0){
            boolean support=CombatBook.weapon(f.wid).support();
            double range=support?22:12;
            if(!targets.isEmpty() && targets.get(0).squaredDistanceTo(path.origin())<=range*range)bolt=targets.get(0);
            else bolt=StrikeArea.best(caster,path.eye(),aim,range,false,.24);
            if(support && BossBattle.reduceEcho(caster))echo*=.50;
        }
        boolean last=next+1>=d.hits();
        for(int i=0;i<targets.size();i++){
            LivingEntity target=targets.get(i);
            boolean main=code==506 && primary!=null?target.getUuid().equals(primary):i==0;
            double ratio=main?1:skill.secondaryPct()*.01;
            double raw=d.perHit()*ratio*scale;
            if(target==bolt){raw+=echo;bolt=null;}
            if(raw>0 && !hit(caster,target,raw,1))continue;
            if(!target.isAlive())continue;
            boolean first=debuffed.add(target.getUuid());
            if(first && d.dotSeconds()>0)
                ElementSystem.periodic(caster,target,d.dotPerSecond()*ratio*scale,d.dotSeconds(),f.wid==3?BURN:POISON,code);
            SkillEffects.impact(this,target,main,first,last,next);
            if(main && !triggered && d.hits()>0){
                triggered=true;
                ElementSystem.trigger(f,target,attr,d.full()*scale);
            }
        }
        if(bolt!=null && hit(caster,bolt,echo,1))fx(bolt,THUNDER,6);
        // V1.4.0：恢复并扩展魂技地形破坏——命中目标时以目标落点为中心；未命中时按技能形状取前方/落点/自身前方，
        // 不再要求必须命中敌人或距离超过 3 格。斗罗城镇与副本由 isProtected 拦截，只有野外自然地形会被破坏。
        if(initial && d.hits()>0 && !CombatBook.weapon(f.wid).support()){
            Vec3d center=null;
            if(!targets.isEmpty())center=targets.get(0).getPos();
            else if(active.area().ground() || active.area().shape().equals("线") || active.area().shape().equals("突"))center=active.end();
            else if(active.area().shape().equals("扇"))center=active.origin().add(active.forward().multiply(Math.max(1.8,active.area().radius()*.55)));
            else if(active.area().shape().equals("身"))center=active.origin().add(active.forward().multiply(2.0));
            else if(active.area().shape().equals("锁") || active.area().shape().equals("链"))center=active.end();
            if(center!=null)DouluoUiMod.strikeTerrain(world,center,skill.slot());
        }
        next++;
        return next<d.hits();
    }
}
