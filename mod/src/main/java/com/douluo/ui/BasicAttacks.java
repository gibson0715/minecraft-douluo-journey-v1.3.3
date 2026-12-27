package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import java.util.*;

import static com.douluo.ui.CombatEvents.*;

/** Light-light-light or sneak + left click. One authoritative active frame per strike. */
final class BasicAttacks {
    private record Attack(Fighter f,ServerWorld world,int tick,int step,boolean heavy,boolean charged,
                          double raw,StrikeArea path) {}
    private static final List<Attack> PENDING=new ArrayList<>();
    static void clear(){ PENDING.clear(); }
    static void cancel(ServerPlayerEntity p){PENDING.removeIf(a->a.f.player==p);}
    static boolean equipped(ServerPlayerEntity p) {
        int w=score(p,"dl_wuhun");
        // V1.4.1 双模式：普攻只认战斗态（dl_wuhun_on 标签），不再看主手是否空手 / 是否持武魂武器
        return w>=1 && w<=16 && score(p,"dl_awakened")==1 && p.getCommandTags().contains("dl_wuhun_on");
    }
    static void request(ServerPlayerEntity p) { request(p,0); }
    static void request(ServerPlayerEntity p,int side) {
        Fighter f=fighter(p);int t=f.now();
        if(!f.active() || !equipped(p) || BossBattle.inCut(p) || f.dodging() || t<f.ready || t<f.nextBasic)return;
        int w=f.wid;
        var basic=CombatBook.weapon(w).basic();
        var style=SpiritStyle.of(w);
        boolean heavy=p.isSneaking(),charged=heavy && f.resource>=style.limit();
        int step=heavy?4:(t-f.lastBasic<38?f.combo%3+1:1);
        int wind=style.wind()+(heavy?4:step==3?1:0);
        double distance=SpiritStyle.reach(w,inForm(p),charged);
        boolean remote=style.arc()==0;
        boolean pierce=w==5 && (charged || inForm(p) || step==1);
        var shape=remote || pierce
                ?new CombatBook.Area("线",0,0,pierce?(charged?1.05:.55):.62,distance,0,0)
                :new CombatBook.Area("扇",distance,0,0,0,Math.min(180,style.arc()+(heavy?38:step==3?22:0)),0);
        if(side!=0 && f.riposte>t)Defense.sideCounter(f,side);
        StrikeArea path=StrikeArea.snapshot(p,shape);
        f.guard.cancel();f.flankUntil=0;f.counterTarget=null;
        if(f.bonus("veil")>0)p.removeStatusEffect(StatusEffects.INVISIBILITY);
        boolean riposte=f.riposte>t;
        f.riposte=0;
        f.combo=heavy?0:step; f.lastBasic=t;
        f.nextBasic=t+basic.ticks()+(heavy?7:0);
        f.ready=t+wind+2;
        double raw=basic.base()*f.multiplier()*SpiritStyle.ratio(w,step,heavy,charged)*(riposte?1.30:1);
        PENDING.add(new Attack(f,p.getServerWorld(),t+wind,step,heavy,charged,raw,path));
        for(var v:watchers(p,BASIC)){
            var b=PacketByteBufs.create();
            b.writeVarInt(p.getId());b.writeUuid(p.getUuid());b.writeByte(w);b.writeByte(step);
            b.writeBoolean(charged);b.writeByte(wind);write(b,path.origin());write(b,path.end());
            b.writeFloat(p.getYaw());
            ServerPlayNetworking.send(v,BASIC,b);
        }
        p.getServerWorld().playSound(null,p.getX(),p.getY(),p.getZ(),
                heavy?SoundEvents.ENTITY_PLAYER_ATTACK_STRONG:SoundEvents.ENTITY_PLAYER_ATTACK_SWEEP,
                SoundCategory.PLAYERS,heavy?.53f:.34f,remote?1.45f:(float)(1.26-.065*wind));
    }
    static void tick() {
        for(Attack a:List.copyOf(PENDING)){
            var f=a.f;var p=f.player;
            if(!p.isAlive() || p.isRemoved() || p.getWorld()!=a.world || !a.f.active()
                    || !equipped(p) || fighter(p)!=f || f.dodging() || f.guarding()){
                PENDING.remove(a);continue;
            }
            if(f.now()<a.tick)continue;
            PENDING.remove(a);
            if(p.squaredDistanceTo(a.path.origin())>25)continue;
            int cap=a.charged && f.wid==5?4:(a.path.area().line()?1:a.heavy?3:a.step==3?2:1);
            BossBattle.attackNode(p);
            List<LivingEntity> enemies=a.path.hits(p,cap);
            if(a.heavy && a.charged && !CombatBook.weapon(f.wid).support())
                CombatGround.hero(p,f.wid,0,a.path,enemies.isEmpty()?null:enemies.get(0));
            boolean main=true;
            for(LivingEntity e:enemies) {
                if(main && BossBattle.execute(f,e)){main=false;break;}
                if(!hit(p,e,a.raw*(main?1:.55),1))continue;
                if(!main)continue;
                main=false;
                SpiritStyle.confirmed(f,e,a.step,a.charged,a.raw);
                if(f.savedElement>0 && f.saveUntil>f.now()){
                    ElementSystem.trigger(f,e,f.savedElement,a.raw);
                    f.savedElement=0;
                }
                if(a.charged)SpiritHonors.earn(p,18+f.wid);
                if(a.heavy && f.wid==1 && inForm(p))BossBattle.poise(e,8);
                feedback(f,SpiritStyle.of(f.wid).accent(),a.step==4&&!a.charged?"重击":SpiritStyle.of(f.wid).action(a.step),
                        a.charged?4:3);
                a.world.playSound(null,e.getX(),e.getY(),e.getZ(),a.heavy?
                        SoundEvents.ENTITY_PLAYER_ATTACK_KNOCKBACK:SoundEvents.ENTITY_PLAYER_ATTACK_CRIT,
                        SoundCategory.PLAYERS,.30f,a.heavy?.82f:1.08f);
            }
        }
    }
}
