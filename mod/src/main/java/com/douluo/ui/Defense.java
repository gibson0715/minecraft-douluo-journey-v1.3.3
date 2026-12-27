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
                || !StrikeArea.enemy(p,enemy))return;
        Vec3d touch=StrikeArea.contactPoint(p,enemy,4.75,true);
        if(touch==null || Math.abs(p.getEyeY()-touch.y)>2.45)return;
        Vec3d start=p.getPos(),base=new Vec3d(enemy.getX(),start.y,enemy.getZ());
        Vec3d away=StrikeArea.horizontal(start.subtract(base));double radius=start.distanceTo(base);
        if(radius<.5)return;
        // On a giant, pivot about the nearest limb and slip tangent to it. Never orbit the entire boss.
        boolean flank=radius>4.75 || enemy.getWidth()>3.5;
        Vec3d normal=StrikeArea.horizontal(start.subtract(touch));
        if(normal.lengthSquared()<.25)normal=away;
        Vec3d tangent=BossPattern.turn(normal,side*90);
        double endRadius=Math.max(1.47,.62+enemy.getWidth()*.5);
        double approach=Math.min(2.45,Math.max(0,start.distanceTo(touch)-1.65));
        Vec3d spot=start;
        for(int i=1;i<=24;i++){
            double u=i/24.;
            Vec3d dir=BossPattern.turn(away,side*109*u);
            spot=flank?start.add(tangent.multiply(1.66*u)).subtract(normal.multiply(approach*u)):
                    base.add(dir.multiply(radius+(endRadius-radius)*u));
            var body=p.getBoundingBox().offset(spot.subtract(start));
            if(!safe(p,body))return;
        }
        Vec3d aim=(flank?touch:base).subtract(spot);
        if(aim.horizontalLength()<.15 || !StrikeArea.visible(p,p.getEyePos().add(spot.subtract(start)),touch))return;
        float yaw=(float)Math.toDegrees(Math.atan2(-aim.x,aim.z));
        fx(p,EVADE,6);
        p.teleport(w,spot.x,spot.y,spot.z,yaw,0);
        p.setVelocity(Vec3d.ZERO);p.velocityModified=true;
        fx(p,AFTERIMAGE,6);
        feedback(f,0x7BE9FF,"借影反击  ·  伤害 +30%",9);
    }
    private static boolean safe(ServerPlayerEntity p,net.minecraft.util.math.Box box){
        var w=p.getServerWorld();
        for(var floor:net.minecraft.util.math.BlockPos.iterate(net.minecraft.util.math.BlockPos.ofFloored(
                box.minX+.02,box.minY-.06,box.minZ+.02),net.minecraft.util.math.BlockPos.ofFloored(
                box.maxX-.02,box.minY-.06,box.maxZ-.02))){
            if(!w.isChunkLoaded(floor))return false;
            var support=w.getBlockState(floor);
            if(!support.isSideSolidFullSquare(w,floor,net.minecraft.util.math.Direction.UP)
                    || support.isOf(net.minecraft.block.Blocks.MAGMA_BLOCK) || support.isOf(net.minecraft.block.Blocks.CACTUS)
                    || !w.getBlockState(floor.up()).isAir() || !w.getBlockState(floor.up(2)).isAir())return false;
        }
        return w.getWorldBorder().contains(box) && w.isSpaceEmpty(p,box) && !w.containsFluid(box);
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
                fx(p,CombatEvents.PARRY,11);
                // A short steel strike with a higher, longer harmonic. The blue response has a lower body.
                var world=p.getServerWorld();
                world.playSound(null,p.getX(),p.getEyeY(),p.getZ(),SoundEvents.ITEM_TRIDENT_HIT,
                        SoundCategory.PLAYERS,.69f,kind==BLUE?.72f:1.04f);
                world.playSound(null,p.getX(),p.getEyeY(),p.getZ(),SoundEvents.BLOCK_ANVIL_PLACE,
                        SoundCategory.PLAYERS,.28f,1.93f);
                world.playSound(null,p.getX(),p.getEyeY(),p.getZ(),SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,
                        SoundCategory.PLAYERS,.66f,kind==BLUE?1.74f:1.28f);
            }
            case BLOCK -> {
                SpiritStyle.defend(f,false,false);
                fx(p,REBOUND,9);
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
