package com.douluo.ui;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.entity.LivingEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import org.slf4j.LoggerFactory;

import java.lang.reflect.Proxy;
import static com.douluo.ui.CombatEvents.*;
import static com.douluo.ui.GuardRules.*;

final class Defense {
    private static boolean rollHook;
    private Defense(){}
    static void connectRoll() {
        if(!FabricLoader.getInstance().isModLoaded("combatroll"))return;
        try {
            String name="net.combatroll.api.event.ServerSideRollEvents";
            Class<?> callback=Class.forName(name+"$PlayerStartRolling");
            Object hook=Proxy.newProxyInstance(callback.getClassLoader(),new Class<?>[]{callback},(o,m,args)->{
                if(m.getName().equals("onPlayerStartedRolling") && args[0] instanceof ServerPlayerEntity p){
                    p.getServer().execute(()->{if(!p.isRemoved())roll(fighter(p),false);});
                    return null;
                }
                return switch(m.getName()){
                    case "hashCode" -> System.identityHashCode(o);
                    case "equals" -> o==args[0];
                    case "toString" -> "DouluoRollListener";
                    default -> null;
                };
            });
            Object event=Class.forName(name).getField("PLAYER_START_ROLLING").get(null);
            Class.forName("net.combatroll.api.event.Event").getMethod("register",Object.class).invoke(event,hook);
            rollHook=true;
        } catch(ReflectiveOperationException | RuntimeException | LinkageError e){
            LoggerFactory.getLogger("douluoui/guard").warn("Combat Roll 事件不可用，将启用内置闪避",e);
        }
    }
    static void fallbackDodge(Fighter f) { if(!rollHook)roll(f,true); }
    private static void roll(Fighter f,boolean move) {
        int t=f.now();
        if(!f.active() || t<f.dodgeReady || f.player.hasVehicle())return;
        var p=f.player;
        f.dodgeUntil=t+EVADE_TICKS;f.lastDodge=t;
        f.dodgeReady=t+(move?24:12);f.guard.cancel();
        if(move) {
            Vec3d dir=StrikeArea.horizontal(p.getVelocity());
            if(dir.lengthSquared()<.5)dir=StrikeArea.flatFromYaw(p.getYaw()).negate();
            p.addVelocity(dir.x*.86,.13,dir.z*.86);
            p.velocityModified=true;
        }
        fx(p,EVADE,8);
        sendState(f);
    }
    static void raise(Fighter f,boolean edge) {
        int t=f.now();
        if(f.dodging() || f.player.isUsingItem())return;
        if(!f.guarding()){
            if(t<f.lastBasic+SpiritStyle.of(f.wid).wind() && t<f.ready)return;
            fx(f.player,GUARD,7);
        }
        if(edge)f.guard.press(t);else f.guard.hold(t);
    }
    private static void openCounter(Fighter f,LivingEntity target,int tick){
        f.flankUntil=tick+STEP;f.counterTarget=target.getUuid();
        f.riposte=tick+RIPOSTE;
    }
    /** Only an explicit strafe + attack may request this. A blocked path falls through to a normal riposte. */
    static void sideCounter(Fighter f,int side){
        var p=f.player;int tick=f.now();
        if(f.flankUntil<=tick || f.counterTarget==null || !p.isOnGround() || p.hasVehicle()
                || p.isFallFlying() || p.isSleeping())return;
        var w=p.getServerWorld();
        if(!(w.getEntity(f.counterTarget) instanceof LivingEntity enemy) || !enemy.isAlive()
                || !StrikeArea.enemy(p,enemy) || p.squaredDistanceTo(enemy)>4.75*4.75
                || Math.abs(p.getY()-enemy.getY())>.55)return;
        Vec3d start=p.getPos(),base=new Vec3d(enemy.getX(),start.y,enemy.getZ());
        Vec3d away=StrikeArea.horizontal(start.subtract(base));double radius=start.distanceTo(base);
        double endRadius=Math.max(1.47,.62+enemy.getWidth()*.5);
        if(radius<.85 || endRadius>2.4 || !StrikeArea.visible(p,p.getEyePos(),enemy.getEyePos()))return;
        // Inspect the whole short arc. Never cross walls, world border, missing floor, fire or liquids.
        Vec3d spot=start;
        for(int i=1;i<=14;i++){
            double u=i/14.;
            Vec3d dir=BossPattern.turn(away,side*109*u);
            spot=base.add(dir.multiply(radius+(endRadius-radius)*u));
            var body=p.getBoundingBox().offset(spot.subtract(start));
            var ground=net.minecraft.util.math.BlockPos.ofFloored(spot.add(0,-.09,0));
            var support=w.getBlockState(ground);
            if(!w.getWorldBorder().contains(body) || !w.isSpaceEmpty(p,body) || w.containsFluid(body)
                    || !support.isSideSolidFullSquare(w,ground,net.minecraft.util.math.Direction.UP)
                    || support.isOf(net.minecraft.block.Blocks.MAGMA_BLOCK) || support.isOf(net.minecraft.block.Blocks.CACTUS)
                    || !w.getBlockState(ground.up()).isAir() || !w.getBlockState(ground.up(2)).isAir())return;
        }
        Vec3d aim=base.subtract(spot);
        float yaw=(float)Math.toDegrees(Math.atan2(-aim.x,aim.z));
        fx(p,EVADE,6);
        p.teleport(w,spot.x,spot.y,spot.z,yaw,0);
        p.setVelocity(Vec3d.ZERO);p.velocityModified=true;
        fx(p,PARRY,6);
        feedback(f,0x7BE9FF,"借影反击  ·  伤害 +30%",9);
    }
    static Result resolve(Fighter f,LivingEntity enemy,int kind) {
        return resolve(f,enemy,kind,enemy.getPos(),Vec3d.ZERO);
    }
    static Result resolve(Fighter f,LivingEntity enemy,int kind,Vec3d origin,Vec3d axis) {
        int t=f.now();var p=f.player;
        // A dash may already have passed the player. Use the locked strike origin, not the new position.
        Vec3d dir=StrikeArea.horizontal(origin.subtract(p.getPos()));
        if(dir.lengthSquared()<.01)dir=axis.negate();
        boolean frontal=dir.lengthSquared()<.01 || facing(StrikeArea.flatFromYaw(p.getYaw()).dotProduct(dir));
        Result result=f.guard.resolve(t,kind,f.dodging(),frontal,p.isBlocking());
        boolean redSlip=result==Result.DODGE && preciseEvade(t-f.lastDodge,kind) && f.concentration!=f.lastDodge;
        f.lastHit=t;
        switch(result){
            case DODGE -> {
                if(f.concentration!=f.lastDodge){
                    f.concentration=f.lastDodge;SpiritStyle.defend(f,false,true);
                    if(redSlip){openCounter(f,enemy,t);f.addMana(3);}
                }
            }
            case PARRY -> {
                f.riposte=t+RIPOSTE;
                SpiritHonors.earn(f.player,16);
                f.surgeUntil=t+SURGE+1;
                if(kind==BLUE){f.addMana(5);openCounter(f,enemy,t);}
                SpiritStyle.defend(f,true,false);
                BossBattle.poise(enemy,kind==BLUE?36:18);
                fx(p,CombatEvents.PARRY,9);
                p.getServerWorld().playSound(null,p.getX(),p.getY(),p.getZ(),SoundEvents.BLOCK_ANVIL_LAND,
                        SoundCategory.PLAYERS,.29f,1.78f);
            }
            case BLOCK -> {
                SpiritStyle.defend(f,false,false);
                fx(p,GUARD,6);
                p.getServerWorld().playSound(null,p.getX(),p.getY(),p.getZ(),SoundEvents.ITEM_SHIELD_BLOCK,
                        SoundCategory.PLAYERS,.57f,1.1f);
            }
            default -> {}
        }
        if(result==Result.PARRY || redSlip)sendState(f);
        if(redSlip){feedback(f,0x92E6FF,"红招擦身  ·  可侧步反击",1);return result;}
        if(kind!=NORMAL || result!=Result.HIT)feedback(f,result==Result.PARRY?0xFFE58B:COLOR[kind],
                GuardRules.feedback(result,kind),switch(result){case PARRY -> 2;case DODGE -> 1;case BLOCK -> 5;default->6;});
        return result;
    }
}
