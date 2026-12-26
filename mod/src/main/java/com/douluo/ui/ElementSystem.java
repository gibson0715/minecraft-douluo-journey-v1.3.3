package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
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
    private record Pulse(ServerPlayerEntity author,LivingEntity enemy,int kind,double raw,int start,int end) {}
    private record Debuff(int until,double value) {}
    private record TimedAttribute(LivingEntity actor,UUID id,int end) {}
    private static final Map<Key,Integer> MARKS=new HashMap<>();
    private static final Map<Key,Pulse> PULSES=new HashMap<>();
    private static final Map<UUID,Debuff> WEAK=new HashMap<>(), WOUNDS=new HashMap<>();
    private static final Map<Key,TimedAttribute> SPEEDS=new HashMap<>();
    private static final UUID SPEED=UUID.fromString("316fdf14-2dc5-4b61-afdd-12008b6591ae");
    private static final UUID SLOWNESS=UUID.fromString("6ae07cac-a45d-4857-a68f-99dc5105ee31");
    private ElementSystem(){}
    static void clear(){MARKS.clear();PULSES.clear();WEAK.clear();WOUNDS.clear();SPEEDS.clear();}
    static void forget(UUID id){
        MARKS.keySet().removeIf(k->k.author.equals(id)||k.target.equals(id));
        PULSES.keySet().removeIf(k->k.author.equals(id)||k.target.equals(id));
        WEAK.remove(id);WOUNDS.remove(id);SPEEDS.keySet().removeIf(k->k.target.equals(id));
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
    static void weaken(LivingEntity e,double n,int ticks){WEAK.put(e.getUuid(),new Debuff(e.getServer().getTicks()+ticks,n));}
    static void wound(LivingEntity e,double n,int ticks){WOUNDS.put(e.getUuid(),new Debuff(e.getServer().getTicks()+ticks,n));}
    static double weakness(LivingEntity e){var v=WEAK.get(e.getUuid());return v==null?0:v.value;}
    public static float heal(LivingEntity e,float value){
        if(e.getWorld().isClient)return value;
        var v=WOUNDS.get(e.getUuid());return v==null?value:(float)(value*(1-v.value));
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
        if(seconds<1 || raw<=0)return;
        int now=p.getServer().getTicks();
        Key key=new Key(p.getUuid(),enemy.getUuid(),kind);
        if(kind==POISON && PULSES.containsKey(key))key=new Key(p.getUuid(),enemy.getUuid(),kind+64);
        PULSES.put(key,new Pulse(p,enemy,kind,raw,now,now+20*seconds));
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
            case RingMeta.ATTR_POISON -> periodic(p,e,raw*.02,3,POISON);
            case RingMeta.ATTR_POWER -> {BossBattle.poise(e,6);push(p,e,.5);}
            case RingMeta.ATTR_ICE -> {
                if(marked(p,e,33)){
                    clearMark(p,e,33);
                    if(BossBattle.isBoss(e)){ BossBattle.poise(e,12);fx(e,SHATTER,8); }
                    else if(!marked(p,e,34)){pace(e,-1,16);fx(e,ICE,16);mark(p,e,34,60);}
                }else{mark(p,e,33,120);pace(e,-.25,40);}
            }
            case RingMeta.ATTR_THUNDER -> {hit(p,e,raw*.04,0);fx(e,THUNDER,10);chain(p,e,raw*.04,1);}
            case RingMeta.ATTR_FIRE -> periodic(p,e,raw*.03,2,BURN);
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
        if(t%20==0)MARKS.values().removeIf(x->x<=t);
        WEAK.values().removeIf(x->x.until<=t); WOUNDS.values().removeIf(x->x.until<=t);
        SPEEDS.values().removeIf(s->{
            if(s.actor.isRemoved())return true;
            if(t<s.end)return false;
            var attr=s.actor.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED);
            if(attr!=null)attr.removeModifier(s.id);
            if(s.id.equals(SLOWNESS))fx(s.actor,SHATTER,7);
            return true;
        });
        for(var entry:List.copyOf(PULSES.entrySet())){
            Pulse a=entry.getValue();
            if(!a.author.isAlive() || a.author.isRemoved() || !a.enemy.isAlive() || a.author.getWorld()!=a.enemy.getWorld()){
                PULSES.remove(entry.getKey());continue;
            }
            if(t>a.start && (t-a.start)%20==0 && t<=a.end)hit(a.author,a.enemy,a.raw,0);
            if(t>=a.end)PULSES.remove(entry.getKey());
        }
    }
}
