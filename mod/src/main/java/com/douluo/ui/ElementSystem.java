package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.Entity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.util.math.Vec3d;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.MathHelper;

import java.util.*;
import static com.douluo.ui.CombatEvents.*;

/** Per-caster marks and finite periodic effects. None of these can trigger another ring proc. */
public final class ElementSystem {
    private record Key(UUID author,UUID target,int id) {}
    /** Independent source lanes. A ring proc must never overwrite a skill's full burn. */
    static final int BASIC_SOURCE=-1, RING_SOURCE=-2;
    record PulseKey(UUID author,UUID target,int kind,int source) {}
    private record Pulse(ServerPlayerEntity author,LivingEntity enemy,int kind,double raw,int start,int end) {}
    private record TimedAttribute(LivingEntity actor,UUID id,int end) {}
    private static final Map<Key,Integer> MARKS=new HashMap<>();
    private static final Map<PulseKey,Pulse> PULSES=new HashMap<>();
    private static final Map<UUID,CombatBalance.Debuffs> WEAK=new HashMap<>(), WOUNDS=new HashMap<>();
    private static final Map<Key,TimedAttribute> SPEEDS=new HashMap<>();
    private static final UUID SPEED=UUID.fromString("316fdf14-2dc5-4b61-afdd-12008b6591ae");
    private static final UUID SLOWNESS=UUID.fromString("6ae07cac-a45d-4857-a68f-99dc5105ee31");
    private record Diversion(MobEntity mob,ServerPlayerEntity owner,Vec3d point,int end) {}
    private static final Map<UUID,Diversion> SHADOWS=new HashMap<>();
    private static final Map<UUID,Integer> QUIET=new HashMap<>();
    private ElementSystem(){}
    static boolean distracted(MobEntity mob,Entity target){
        if(mob.getWorld().isClient || BossBattle.isBoss(mob))return false;
        UUID id=mob.getUuid();
        if(QUIET.containsKey(id) || SHADOWS.containsKey(id))return true;
        return target instanceof ServerPlayerEntity p && mob.squaredDistanceTo(p)>9 && veiled(p);
    }
    static void decoy(ServerPlayerEntity p,int ticks){
        Vec3d at=p.getPos();
        for(LivingEntity e:near(p,p,9,12)){
            if(!(e instanceof MobEntity mob) || BossBattle.isBoss(mob) || !SoulBeastManager.isTargetAllowed(mob,p))continue;
            if(!(mob instanceof HostileEntity) && mob.getTarget()!=p)continue;
            mob.setTarget(null);
            SHADOWS.put(mob.getUuid(),new Diversion(mob,p,at,p.getServer().getTicks()+ticks));
            direct(mob,at);
        }
    }
    private static void direct(MobEntity m,Vec3d at){
        m.getLookControl().lookAt(at.x,at.y+1.1,at.z);
        if(m.squaredDistanceTo(at)>1.25)m.getNavigation().startMovingTo(at.x,at.y,at.z,1.05);
        else m.getNavigation().stop();
    }
    private static void diversions(int now){
        QUIET.values().removeIf(t->t<=now);
        SHADOWS.values().removeIf(d->{
            var m=d.mob;
            if(m.isRemoved() || !m.isAlive())return true;
            if(d.end<=now || !d.owner.isAlive() || d.owner.isRemoved() || m.getWorld()!=d.owner.getWorld()){
                m.getNavigation().stop();
                return true;
            }
            if(now%7==0)direct(m,d.point);
            return false;
        });
    }
    static void silence(LivingEntity e,int ticks){
        if(BossBattle.isBoss(e)){BossBattle.silence(e,ticks);return;}
        if(e instanceof MobEntity mob){
            QUIET.put(mob.getUuid(),mob.getServer().getTicks()+ticks);
            mob.setTarget(null);mob.stopUsingItem();
            mob.getNavigation().stop();
        }
        fx(e,STUN,ticks);
    }
    private static void removeTempo(TimedAttribute s){
        var attr=s.actor.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED);
        if(attr!=null)attr.removeModifier(s.id);
    }
    static void clear(){
        SHADOWS.clear();QUIET.clear();
        SPEEDS.values().forEach(ElementSystem::removeTempo);
        MARKS.clear();PULSES.clear();WEAK.clear();WOUNDS.clear();SPEEDS.clear();
    }
    static void forget(UUID id){
        MARKS.keySet().removeIf(k->k.author.equals(id)||k.target.equals(id));
        PULSES.keySet().removeIf(k->k.author.equals(id)||k.target.equals(id));
        SHADOWS.remove(id);QUIET.remove(id);
        WEAK.remove(id);WOUNDS.remove(id);
        SPEEDS.entrySet().removeIf(entry->{
            if(!entry.getKey().target.equals(id))return false;
            removeTempo(entry.getValue());
            return true;
        });
    }
    static boolean marked(ServerPlayerEntity p,LivingEntity e,int id){
        return MARKS.getOrDefault(new Key(p.getUuid(),e.getUuid(),id),-1)>p.getServer().getTicks();
    }
    static void mark(ServerPlayerEntity p,LivingEntity e,int id,int ticks){
        MARKS.put(new Key(p.getUuid(),e.getUuid(),id),p.getServer().getTicks()+ticks);
        if(id<20)fx(e,MARK,ticks);
    }
    static void clearMark(ServerPlayerEntity p,LivingEntity e,int id){
        MARKS.remove(new Key(p.getUuid(),e.getUuid(),id));
        if(id<20)fx(e,MARK,0);
    }
    static boolean affected(LivingEntity e,int kind){
        for(Pulse pulse:PULSES.values())if(pulse.enemy==e && pulse.kind==kind)return true;
        return false;
    }
    static void weaken(LivingEntity e,double n,int ticks){
        WEAK.computeIfAbsent(e.getUuid(),k->new CombatBalance.Debuffs()).apply(e.getServer().getTicks(),ticks,n);
    }
    static void wound(LivingEntity e,double n,int ticks){
        WOUNDS.computeIfAbsent(e.getUuid(),k->new CombatBalance.Debuffs()).apply(e.getServer().getTicks(),ticks,n);
    }
    static double weakness(LivingEntity e){
        var v=WEAK.get(e.getUuid());
        var status=e.getStatusEffect(StatusEffects.WEAKNESS);
        return CombatBalance.weakness(v==null?0:v.amount(e.getServer().getTicks()),status==null?0:1+status.getAmplifier());
    }
    public static float heal(LivingEntity e,float value){
        if(e.getWorld().isClient)return value;
        var v=WOUNDS.get(e.getUuid());return v==null?value:(float)(value*(1-v.amount(e.getServer().getTicks())));
    }

    // The old radius selector also hit passive animals, pets and merchants.
    static void domain(ServerPlayerEntity p){
        boolean full=p.getCommandTags().contains("dl_killing_domain_awakened");
        int reach=full?16:12;
        for(var e:p.getServerWorld().getEntitiesByClass(LivingEntity.class,p.getBoundingBox().expand(reach),
                a->(a instanceof HostileEntity || a.getCommandTags().contains("dl_soulbeast") || BossBattle.isBoss(a))
                        && StrikeArea.enemy(p,a) && p.squaredDistanceTo(a)<=reach*reach)){
            if(!StrikeArea.visible(p,p.getEyePos(),e.getBoundingBox().getCenter()))continue;
            if(BossBattle.isBoss(e))weaken(e,full?.12:.06,40);
            else SkillEffects.potion(e,StatusEffects.WEAKNESS,40,full?1:0);
            if(p.squaredDistanceTo(e)<=144)SkillEffects.slow(e,.15,40);
        }
    }
    static void pace(LivingEntity e,double n,int ticks){
        if(ticks<=0 || (n<0 && e instanceof ServerPlayerEntity p && fighter(p).cleanseUntil>p.getServer().getTicks()))return;
        var attr=e.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED);
        if(attr==null)return;
        UUID id=n>0?SPEED:SLOWNESS;
        Key key=new Key(id,e.getUuid(),0);
        EntityAttributeModifier old=attr.getModifier(id);
        if(old!=null && Math.abs(old.getValue())>Math.abs(n) && SPEEDS.containsKey(key))return;
        if(old!=null)attr.removeModifier(id);
        attr.addTemporaryModifier(new EntityAttributeModifier(id,"douluo.tempo",n,EntityAttributeModifier.Operation.MULTIPLY_TOTAL));
        SPEEDS.put(key,new TimedAttribute(e,id,e.getServer().getTicks()+ticks));
        if(n<0 && n>-.95)fx(e,SLOW,ticks);
    }
    static void thaw(LivingEntity e){
        var attr=e.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED);
        if(attr!=null)attr.removeModifier(SLOWNESS);
        SPEEDS.remove(new Key(SLOWNESS,e.getUuid(),0));
        e.removeStatusEffect(StatusEffects.SLOWNESS);
        fx(e,SLOW,0);fx(e,ICE,0);
    }
    static void periodic(ServerPlayerEntity p,LivingEntity enemy,double raw,int seconds,int kind){
        periodic(p,enemy,raw,seconds,kind,BASIC_SOURCE);
    }
    static void periodic(ServerPlayerEntity p,LivingEntity enemy,double raw,int seconds,int kind,int source){
        if(seconds<1 || !(raw>0) || !Double.isFinite(raw))return;
        int now=p.getServer().getTicks();
        if(kind==BURN && enemy.isTouchingWater()){
            fx(enemy,DOUSE,14);
            return;
        }
        var key=new PulseKey(p.getUuid(),enemy.getUuid(),kind,source);
        Pulse previous=PULSES.get(key);
        // An early refresh extends the effect without postponing the first tick indefinitely.
        int start=previous!=null && previous.end>=now && previous.enemy==enemy && previous.author==p?previous.start:now;
        PULSES.put(key,new Pulse(p,enemy,kind,raw,start,now+20*seconds));
        fx(enemy,kind,seconds*20);
    }
    static void chain(ServerPlayerEntity p,LivingEntity e,double raw,int count){
        Set<UUID> seen=new HashSet<>(); seen.add(e.getUuid());
        for(int i=0;i<count;i++){
            var options=near(p,e,5,8);
            LivingEntity next=options.stream().filter(x->!seen.contains(x.getUuid())).findFirst().orElse(null);
            if(next==null)return;
            seen.add(next.getUuid());hit(p,next,raw,0);fx(next,THUNDER,10);e=next;
        }
    }
    static void trigger(Fighter f,LivingEntity e,int attr,double raw){
        var p=f.player;
        if(attr<=0 || e==null || !e.isAlive())return;
        switch(attr){
            case RingMeta.ATTR_POISON -> periodic(p,e,raw*.02,3,POISON,RING_SOURCE);
            case RingMeta.ATTR_POWER -> {BossBattle.poise(e,6);push(p,e,.5);}
            case RingMeta.ATTR_ICE -> {
                if(marked(p,e,33)){
                    clearMark(p,e,33);
                    if(BossBattle.isBoss(e)){ BossBattle.poise(e,12);fx(e,SHATTER,8); }
                    else if(!marked(p,e,34)){pace(e,-1,16);fx(e,ICE,16);mark(p,e,34,60);}
                }else{mark(p,e,33,120);pace(e,-.25,40);}
            }
            case RingMeta.ATTR_THUNDER -> {hit(p,e,raw*.04,0);fx(e,THUNDER,10);chain(p,e,raw*.04,1);}
            case RingMeta.ATTR_FIRE -> periodic(p,e,raw*.03,2,BURN,RING_SOURCE);
            case RingMeta.ATTR_SHADOW -> {
                weaken(e,.06,60); fx(e,MIST,25);
                if(!BossBattle.isBoss(e))SkillEffects.potion(e,StatusEffects.BLINDNESS,12,0);
            }
            case RingMeta.ATTR_LIFE -> {
                if(f.nextLife<=f.now()){combatHeal(p);f.nextLife=f.now()+80;}
            }
            case RingMeta.ATTR_WIND -> SkillEffects.speed(p,.15,60);
            case RingMeta.ATTR_SPIRIT -> {BossBattle.poise(e,8);if(!BossBattle.isBoss(e))SkillEffects.root(e,16,0);}
        }
    }
    private static void combatHeal(ServerPlayerEntity p){ CombatEvents.heal(p,.025); }
    static void tick(MinecraftServer server){
        int t=server.getTicks();
        diversions(t);
        if(t%20==0)MARKS.values().removeIf(x->x<=t);
        WEAK.values().removeIf(x->x.expired(t)); WOUNDS.values().removeIf(x->x.expired(t));
        SPEEDS.values().removeIf(s->{
            if(s.actor.isRemoved())return true;
            if(t<s.end)return false;
            removeTempo(s);
            if(s.id.equals(SLOWNESS))fx(s.actor,SHATTER,7);
            return true;
        });
        for(var entry:List.copyOf(PULSES.entrySet())){
            Pulse a=entry.getValue();
            // A previous tick may have advanced the same boss into its second life.
            if(PULSES.get(entry.getKey())!=a)continue;
            if(!a.author.isAlive() || a.author.isRemoved() || !a.enemy.isAlive() || a.enemy.isRemoved() || a.author.getWorld()!=a.enemy.getWorld()){
                PULSES.remove(entry.getKey());continue;
            }
            if(a.kind==BURN && a.enemy.isTouchingWater()){
                // Extinguish every independent burn lane, never a toxin or
                // the original strike. One packet per immersion, not per source.
                PULSES.values().removeIf(v->v.kind==BURN && v.enemy==a.enemy);
                fx(a.enemy,DOUSE,14);
                continue;
            }
            if(t>a.start && (t-a.start)%20==0 && t<=a.end)hit(a.author,a.enemy,a.raw,0);
            if(t>=a.end)PULSES.remove(entry.getKey());
        }
    }
}
