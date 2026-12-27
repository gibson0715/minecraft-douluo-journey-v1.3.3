package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.Camera;
import net.minecraft.entity.Entity;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import static java.lang.Math.*;

/** Third-person combat framing. The reticle converges on the player's actual aim ray. */
public final class Shoulder {
    private static float amount,previous,strength,last;
    private static double lastTime=Double.NaN,distance,focus,extensionGain;
    static void reset(){amount=previous=strength=last=0;leave();}
    public static void leave(){lastTime=Double.NaN;}
    private static double approach(double value,double target,double dt,double tau){
        return value+(target-value)*-expm1(-dt/tau);
    }
    static void tick(MinecraftClient c){
        if(!SceneOptions.current.camera || !SceneOptions.current.shoulder){reset();return;}
        boolean form=SceneDirector.embodied(c.player);
        boolean active=CombatInput.locked() || form;
        previous=amount;last=strength;
        amount=MathHelper.lerp(.23f,amount,active?1:0);
        strength=MathHelper.lerp(.16f,strength,form?1:0);
    }
    public static BossStage.Shot offset(Camera camera,Entity player,float dt){
        var c=MinecraftClient.getInstance();
        if(!SceneOptions.current.camera || !SceneOptions.current.shoulder || c.player==null || c.world==null ||
                c.player!=player || c.getCameraEntity()!=player || player.isSpectator() || !player.isAlive() || player.hasVehicle() ||
                c.player.isFallFlying() || c.player.isSleeping() || c.player.isUsingSpyglass()){
            leave();return null;
        }
        dt=MathHelper.clamp(dt,0f,1f);
        double blend=MathHelper.lerp(dt,previous,amount);
        if(blend<.001){leave();return null;}
        double extension=MathHelper.lerp(dt,last,strength);
        Vec3d original=camera.getPos(),eye=player.getCameraPosVec(dt);
        double r=original.distanceTo(eye);
        double now=CinematicLens.clock(dt);
        boolean fresh=Double.isNaN(lastTime) || now<lastTime-1;
        double step=fresh?0:MathHelper.clamp(now-lastTime,0.,4.);
        if(fresh){distance=r;focus=11;extensionGain=0;}
        if(fresh || step>0)lastTime=now;
        // Vanilla has already interpolated crouching, player orientation and F5 obstruction.
        // Infer its pivot on the same ray. Never filter yaw or player translation.
        float yaw=camera.getYaw(),pitch=camera.getPitch();
        Vec3d axis=Vec3d.fromPolar(pitch,yaw);
        Vec3d pivot=original.add(axis.multiply(r));
        double weight=blend*BossStage.ease(.83,3.8,r);
        double rise=(.18+.31*extension)*weight;
        double reach=(.35+1.32*extension)*weight;
        // A nearly axial camera hides the enemy behind the player's head.
        // Offset along camera-right and converge at the actual selected depth.
        double side=(.94+.23*extension)*weight*(1-BossStage.ease(52,81,abs(pitch)));
        double az=toRadians(yaw);
        Vec3d goal=original.add(-cos(az)*side,rise,-sin(az)*side).subtract(axis.multiply(reach));
        double safe=weight>0?CinematicLens.clearance(player,pivot,goal):1;
        // A corner can cut into the extension. Keep vanilla's checked camera at zero
        // extension instead of pulling it even closer than vanilla as the mode fades.
        double extra=goal.distanceTo(pivot)-r;
        double gain=extra>.00001?MathHelper.clamp((safe*(r+extra)-r)/extra,0.,1.):0;
        // Recover the vertical offset along with the boom so that clearing cover
        // cannot move the reticle up by the entire shoulder height in one frame.
        gain=min(gain,approach(extensionGain,gain,step,1.82));
        Vec3d place=original.lerp(goal,gain);
        if(gain>0 && gain<.999 && CinematicLens.clearance(player,pivot,place)<.999){
            gain=0;place=original;
        }
        extensionGain=gain;
        double allowed=place.distanceTo(pivot);
        // Immediate inward clipping, time-based recovery out of a doorway. Preserve the
        // vanilla endpoint as the framing itself blends out.
        distance=min(allowed,approach(distance,allowed,step,2.12));
        double back=allowed>.001?1-blend*(1-distance/allowed):1;
        place=pivot.lerp(place,back);
        HitResult aim=c.crosshairTarget;
        double target=aim!=null && aim.getType()!=HitResult.Type.MISS
                ?MathHelper.clamp(eye.distanceTo(aim.getPos()),2.7,14):11;
        target=CombatInput.convergence(eye,dt,target);
        focus=approach(focus,target,step,2.35);
        double lift=rise*gain*back;
        double a=toRadians(pitch);
        double boom=focus+(r+reach*gain)*back;
        double along=cos(a)*boom,lateral=side*gain*back;
        double tilt=atan2(sin(a)*boom+lift,hypot(along,lateral));
        double turn=atan2(-lateral,max(.001,along));
        return new BossStage.Shot(place,(float)(yaw+toDegrees(turn)),(float)toDegrees(tilt));
    }
    private Shoulder(){}
}
