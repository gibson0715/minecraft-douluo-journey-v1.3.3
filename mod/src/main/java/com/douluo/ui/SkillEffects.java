package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;

import java.util.*;

import static com.douluo.ui.CombatEvents.*;
import static com.douluo.ui.ElementSystem.*;

/** Utility and control are applied off the same active frames and recipient lists as direct damage. */
final class SkillEffects {
    private SkillEffects(){}
    static void potion(LivingEntity e,StatusEffect status,int ticks,int level){
        e.addStatusEffect(new StatusEffectInstance(status,ticks,level,false,false,true));
    }
    static void speed(LivingEntity e,double n,int ticks){pace(e,n,ticks);}
    static void slow(LivingEntity e,double n,int ticks){pace(e,-n,ticks);}
    static void root(LivingEntity e,int ticks,int posture){
        if(BossBattle.isBoss(e)){BossBattle.poise(e,posture);return;}
        if(e instanceof ServerPlayerEntity p) {
            Fighter f=fighter(p);
            if(f.cleanseUntil>f.now())return;
            if(f.escape>f.now()){f.escape=0;thaw(e);return;}
            ticks=Math.min(16,ticks);
            pace(e,-1,ticks);
            f.cleanseUntil=f.now()+ticks+60;
        }else pace(e,-1,ticks);
        fx(e,STUN,ticks);
    }
    static void lift(LivingEntity e,int ticks,int posture){
        if(BossBattle.isBoss(e)){BossBattle.poise(e,posture);return;}
        e.addVelocity(0,.32+ticks*.012,0);e.velocityModified=true;fx(e,STUN,ticks);
    }
    static void pull(LivingEntity e,Vec3d to,double blocks){
        if(BossBattle.isBoss(e))return;
        Vec3d d=StrikeArea.horizontal(to.subtract(e.getPos())).multiply(Math.min(1.08,blocks*.38));
        e.addVelocity(d.x,.12,d.z);e.velocityModified=true;
    }
    static boolean behind(ServerPlayerEntity p,LivingEntity e){
        return StrikeArea.flatFromYaw(e.getYaw()).dotProduct(StrikeArea.horizontal(p.getPos().subtract(e.getPos())))<-.38;
    }
    static void taunt(ServerPlayerEntity p,LivingEntity e,int ticks){
        if(BossBattle.isBoss(e))BossBattle.taunt(e,p,ticks);
        else if(e instanceof MobEntity mob)mob.setTarget(p);
    }
    static void cleanse(ServerPlayerEntity p,int count){
        if(count<=0)return;
        for(StatusEffect effect:List.of(StatusEffects.POISON,StatusEffects.WITHER,StatusEffects.WEAKNESS,
                StatusEffects.BLINDNESS,StatusEffects.MINING_FATIGUE,StatusEffects.SLOWNESS,StatusEffects.NAUSEA)){
            if(p.removeStatusEffect(effect)&&--count==0)break;
        }
        if(count>0)thaw(p);
        fx(p,HEAL,11);
    }
    static void step(ServerPlayerEntity p,double forward,double lateral){
        Vec3d f=StrikeArea.flatFromYaw(p.getYaw());
        travel(p,p.getPos().add(f.multiply(forward)).add(f.z*lateral,0,-f.x*lateral));
    }
    /** Replay the horizontal dash, sampling its height anew rather than applying the
     * target-height gate to the accumulated elevation change of the forecast. */
    static Vec3d dash(ServerPlayerEntity p,Vec3d origin,Vec3d dest){
        if(Math.abs(p.getY()-origin.y)>1.3)return p.getPos();
        return travel(p,new Vec3d(dest.x,p.getY(),dest.z));
    }
    static Vec3d travel(ServerPlayerEntity p,Vec3d dest){
        // Recheck at impact in case a door closed or the footing changed during the windup.
        Vec3d safe=StrikeArea.travelEnd(p,dest);
        if(safe.squaredDistanceTo(p.getPos())>.01)p.requestTeleport(safe.x,safe.y,safe.z);
        return safe;
    }
    private static void restore(Fighter f,ServerPlayerEntity target,double fraction) {
        CombatEvents.heal(target,fraction*(inForm(f.player)&&f.wid==14?1.15:1));
    }
    private static void antiDot(ServerPlayerEntity p) {
        p.extinguish();
        p.removeStatusEffect(StatusEffects.POISON);p.removeStatusEffect(StatusEffects.WITHER);
        fx(p,BURN,0);fx(p,POISON,0);
    }
    private static void slowFall(ServerPlayerEntity p,int ticks){potion(p,StatusEffects.SLOW_FALLING,ticks,0);}
    static void activate(SkillCastController c){
        Fighter f=c.f;var p=c.caster;int k=c.code,t=f.now();
        switch(k){
            case 102 -> {f.shield(.16,80);f.apply("steady",1,20);}
            case 104 -> {
                c.shatterPoise=CombatBalance.shatter(f.wardUntil>t?f.ward:0,p.getMaxHealth());
                if(c.shatterPoise>0){
                    f.ward=0;f.wardUntil=0;fx(p,WARD,0);fx(p,SHATTER,11);
                }
            }
            case 107 -> f.apply("steady",.50,300);
            case 203 -> speed(p,.18,100);
            case 204 -> f.shield(.10,100);
            case 303 -> {antiDot(p);restore(f,p,.16);potion(p,StatusEffects.FIRE_RESISTANCE,100,0);}
            case 306 -> slowFall(p,60);
            case 307 -> {slowFall(p,300);f.apply("dotRes",.2,300);}
            case 310 -> {cleanse(p,2);restore(f,p,.20);}
            case 402 -> {f.shield(.18,80);f.apply("steady",1,20);}
            case 403 -> {f.apply("resist",.22,120);f.apply("claw",1,120);}
            case 405 -> f.apply("resist",.18,80);
            case 407 -> {f.shield(.20,120);f.apply("steady",1,60);}
            case 503 -> {f.recast=t+80;f.shield(.10,80);}
            case 504 -> f.apply("resist",.20,40);
            case 510 -> f.apply("steady",1,120);
            case 601 -> {if(f.bonus("purge")==0){p.removeStatusEffect(StatusEffects.WEAKNESS);f.apply("purge",1,120);}}
            case 602 -> {slowFall(p,80);f.shield(.08,60);}
            case 607 -> slowFall(p,300);
            case 609 -> f.apply("resist",.15,60);
            case 805 -> f.shield(.16,100);
            case 904 -> {fx(p,MIST,40);fx(p,AFTERIMAGE,40);decoy(p,40);}
            case 907 -> speed(p,.22,300);
            case 908 -> f.cleanseUntil=t+12;
            case 1002 -> {f.shield(.15,100);thaw(p);}
            case 1007 -> f.apply("resist",.12,120);
            case 1104 -> {f.shield(.12,100);antiDot(p);}
            case 1109 -> f.grantLife();
            case 1202 -> {potion(p,StatusEffects.INVISIBILITY,40,0);f.apply("veil",1,40);}
            case 1204 -> {f.apply("resist",.15,60);f.apply("veilRange",1,60);fx(p,MIST,60);}
            case 1207 -> {speed(p,.20,300);f.escape=t+300;}
            case 1210 -> f.shield(.20,120);
            case 1501,1503 -> f.lastMeal=c.skill.slot();
            case 1604 -> f.apply("resist",.15,40);
            case 1606 -> {f.immuneUntil=t+24;speed(p,.15,64);fx(p,WARD,24);}
            case 1608 -> f.cleanseUntil=t+12;
            case 1609 -> slowFall(p,80);
        }
        if(f.wid<13 && !Set.of(408,410,603,604,607,608,610,709,710,1010).contains(k) || f.wid==16 && k!=1610)return;
        List<ServerPlayerEntity> group=c.path.allies(p,c.skill.targetCap(),k);
        for(int i=0;i<group.size();i++) {
            var a=group.get(i);Fighter ally=fighter(a);
            int choice=k==1507?1500+f.lastMeal:k;
            switch(choice) {
                case 408 -> ally.apply("resist",.12,120);
                case 410 -> ally.shield(.16,120);
                case 603 -> restore(f,a,.06);
                case 604 -> ally.shield(.10,80);
                case 607 -> cleanse(a,1);
                case 608 -> ally.apply("regen",.02,100);
                case 610 -> {cleanse(a,2);ally.shield(.12,100);}
                case 709 -> ally.shield(.12,100);
                case 710 -> ally.apply("regen",.015,120);
                case 1010 -> ally.shield(.10,100);
                case 1301 -> ally.apply("attack",.12,120);
                case 1302 -> {speed(a,.22,100);thaw(a);}
                case 1303 -> ally.apply("resist",.18,100);
                case 1304 -> {ally.shield(.14,100);ally.apply("steady",1,20);}
                case 1305 -> ally.apply("attack",.18,120);
                case 1306 -> {cleanse(a,1);if(a!=p)ally.addMana(10);}
                case 1307 -> {ally.apply("attack",.12,200);ally.apply("resist",.10,120);}
                case 1308 -> {ally.shield(.20,120);ally.apply("resist",.25,40);}
                case 1309 -> {
                    if(ally.immunityLock<=t){ally.immuneUntil=t+30;ally.immunityLock=t+600;
                        ally.cleanseUntil=t+30;thaw(a);cleanse(a,3);fx(a,WARD,30);}
                    else continue;
                }
                case 1310 -> {ally.apply("attack",.20,160);ally.apply("resist",.15,160);}
                case 1401 -> restore(f,a,i==0?.07:.04);
                case 1402,1406 -> ally.apply("regen",.03*(inForm(p)?1.15:1),80);
                case 1403 -> {cleanse(a,2);restore(f,a,.05);}
                case 1404 -> {ally.shield(.12,100);thaw(a);}
                case 1405 -> {restore(f,a,.12);ally.apply("resist",.15,80);}
                case 1407 -> restore(f,a,.12);
                case 1408 -> {if(!ally.grantLife())continue;}
                case 1409 -> {ally.apply("regen",.03*(inForm(p)?1.15:1),120);cleanse(a,1);}
                case 1410 -> {restore(f,a,.25);ally.shield(.16,120);}
                case 1501 -> {restore(f,a,.08);if(a!=p)ally.addMana(3);}
                case 1502 -> {antiDot(a);ally.apply("dotRes",.25,100);}
                case 1503 -> {ally.apply("attack",.12,100);speed(a,.15,100);}
                case 1504 -> {ally.apply("regen",.02,100);if(a!=p)ally.addMana(6);}
                case 1505 -> {WingGift.serve(a);speed(a,.25,120);}
                case 1506 -> {ally.apply("attack",.16,140);a.removeStatusEffect(StatusEffects.WEAKNESS);}
                case 1508 -> {ally.shield(.18,100);ally.cleanseUntil=t+20;}
                case 1509 -> {restore(f,a,.16);ally.apply("resist",.20,100);}
                case 1510 -> {restore(f,a,.20);if(a!=p)ally.addMana(25);}
                case 1610 -> speed(a,.20,100);
                default -> {continue;}
            }
            // The wing gift carries a separate lifespan, refresh and landing protocol.
            if(choice!=1505)CombatEvents.bless(p,a,k,choice);
        }
    }

    static void impact(SkillCastController c,LivingEntity e,boolean main,boolean first,boolean last,int pass) {
        var f=c.f;var p=c.caster;int k=c.code;
        boolean boss=BossBattle.isBoss(e),mark=marked(p,e,f.wid);
        if(first) switch(k) {
            case 101 -> { push(p,e,1);BossBattle.poise(e,5); }
            case 104 -> BossBattle.poise(e,16+c.shatterPoise);
            case 105 -> slow(e,.25,60);
            case 108 -> root(e,20,24);
            case 110 -> root(e,60,35);
            case 201,202,206 -> {mark(p,e,2,c.form?200:120);fx(e,THUNDER,10);if(k==201)slow(e,.15,30);}
            case 203 -> { if(mark)BossBattle.poise(e,8); }
            case 205 -> {if(mark)silence(e,20);fx(e,THUNDER,12);}
            case 209 -> {if(mark){BossBattle.poise(e,22);clearMark(p,e,2);}}
            case 302 -> lift(e,10,3);
            case 304 -> push(p,e,1);
            case 309 -> slow(e,.25,100);
            case 401 -> {if(main)potion(e,StatusEffects.GLOWING,80,0);}
            case 405,408,410 -> taunt(p,e,k==410?80:60);
            case 409 -> {push(p,e,2);BossBattle.poise(e,26);}
            case 501,509 -> mark(p,e,5,c.form?200:120);
            case 504 -> slow(e,.25,80);
            case 505 -> {push(p,e,1.5);if(mark)BossBattle.poise(e,16);}
            case 508 -> root(e,20,mark?12:0);
            case 510 -> {if(mark)slow(e,.30,120);}
            case 605 -> { e.setAbsorptionAmount(0);BossBattle.poise(e,10); }
            case 606 -> { if(boss)BossBattle.interrupt(e);else root(e,20,0); }
            case 701,704 -> {
                if(k==701)root(e,14,6);else slow(e,.30,80);
                mark(p,e,7,120);
                if(c.form)for(var other:near(p,e,4,1))mark(p,other,7,120);
                fx(e,TETHER,24);
            }
            case 702 -> {if(mark)root(e,24,10);else slow(e,.30,40);}
            case 703,706 -> {if(mark){if(k==703)BossBattle.poise(e,14);else root(e,20,9);clearMark(p,e,7);}}
            case 708 -> {pull(e,c.path.origin().lerp(c.path.end(),.5),2);if(main)BossBattle.poise(e,18);}
            case 709 -> root(e,30,12);
            case 710 -> slow(e,.35,120);
            case 801,802,806,809,810 -> {
                if(k==802)slow(e,.20,60);
                if(k==806 && !boss)potion(e,StatusEffects.BLINDNESS,20,0);
                if(k==809 && mark)BossBattle.poise(e,16);
                if(k==810)wound(e,.35,120);
                mark(p,e,8,120);
            }
            case 803 -> {if(mark)root(e,16,8);else slow(e,.25,40);}
            case 804 -> weaken(e,.10,80);
            case 808 -> root(e,30,25);
            case 901,905 -> {if(main && behind(p,e))f.addMana(k==901?1:2);}
            case 903 -> {if(main && mark)BossBattle.poise(e,9);}
            case 908 -> {if(main)travel(p,e.getPos().subtract(StrikeArea.flatFromYaw(e.getYaw()).multiply(1.35)));}
            case 1001,1003,1005 -> {
                mark(p,e,10,c.form?200:120);
                if(k==1005)pull(e,c.path.end(),2);else slow(e,k==1001?.15:.25,k==1001?20:60);
            }
            case 1004,1008 -> {if(mark){if(k==1004)BossBattle.poise(e,10);else root(e,20,10);clearMark(p,e,10);}}
            case 1006 -> slow(e,.30,40);
            case 1009 -> root(e,30,28);
            case 1101 -> {if(main)root(e,12,6);mark(p,e,11,120);fx(e,TETHER,26);}
            case 1102 -> {if(main && mark)restore(f,p,.03);}
            case 1103 -> slow(e,.20,60);
            case 1105,1110 -> wound(e,k==1105?.25:.40,k==1105?80:100);
            case 1106 -> {if(mark){BossBattle.poise(e,16);if(main)restore(f,p,.06);}}
            case 1107 -> {if(main)restore(f,p,.10);}
            case 1201 -> {mark(p,e,12,100);slow(e,.15,20);}
            case 1203 -> {if(mark)root(e,16,8);}
            case 1205 -> {if(boss)BossBattle.poise(e,14);else pull(e,p.getPos(),3);}
            case 1206 -> slow(e,.30,60);
            case 1208 -> mark(p,e,12,100);
            case 1210 -> pull(e,c.path.end(),3);
            case 1601 -> lift(e,10,6);
            case 1602 -> root(e,20,12);
            case 1607 -> root(e,24,10);
            case 1609 -> slow(e,.30,60);
        }
        if(last) switch(k){
            case 103 -> BossBattle.poise(e,10);
            case 106 -> push(p,e,2);
            case 109,909 -> BossBattle.poise(e,25);
            case 208,609 -> root(e,20,11);
            case 210,1610 -> root(e,30,14);
            case 404 -> slow(e,.20,60);
            case 406 -> lift(e,14,18);
            case 509,1608 -> BossBattle.poise(e,20);
            case 705 -> lift(e,12,7);
            case 902 -> mark(p,e,9,100);
            case 1010 -> pull(e,c.path.end(),3);
            case 1209 -> {root(e,24,12);clearMark(p,e,12);}
            case 1603 -> BossBattle.poise(e,12);
        }
    }
}
