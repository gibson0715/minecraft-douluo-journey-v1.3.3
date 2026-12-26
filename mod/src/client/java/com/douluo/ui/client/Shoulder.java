package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.Camera;
import net.minecraft.entity.Entity;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;
import static java.lang.Math.*;

/** Third-person combat framing. The reticle converges on the player's actual aim ray. */
public final class Shoulder {
    private static float amount,previous,strength,last;
    static void reset(){amount=previous=strength=last=0;}
    static void tick(MinecraftClient c){
        boolean form=SceneDirector.embodied(c.player);
        boolean active=CombatInput.stance || CombatInput.guarding || BossStage.engaged() || form;
        previous=amount;last=strength;
        amount=MathHelper.lerp(.23f,amount,active?1:0);
        strength=MathHelper.lerp(.16f,strength,form?1:0);
    }
    public static BossStage.Shot offset(Camera camera,Entity player,float dt){
        var c=MinecraftClient.getInstance();
        if(!SceneOptions.current.camera || !SceneOptions.current.shoulder || c.player==null || c.world==null ||
                c.player!=player || player.isSpectator() || !player.isAlive() || player.hasVehicle() ||
                c.player.isFallFlying() || c.player.isSleeping() || c.player.isUsingSpyglass())return null;
        double blend=MathHelper.lerp(dt,previous,amount);
        if(blend<.016)return null;
        double extension=MathHelper.lerp(dt,last,strength);
        Vec3d original=camera.getPos(),eye=player.getCameraPosVec(dt);
        double r=original.distanceTo(eye);
        if(r<1)return null;
        Vec3d axis=player.getRotationVec(dt).normalize();
        Vec3d side=new Vec3d(-axis.z,0,axis.x).normalize();
        double weight=blend*min(1,(r-1)/2.8);
        // Crew behind the shoulder; add headroom for the scale of the seventh spirit.
        Vec3d goal=original.add(side.multiply((.89+.27*extension)*weight)).add(0,(.31+.45*extension)*weight,0)
                .subtract(axis.multiply((.43+1.57*extension)*weight));
        double ratio=1;
        for(int i=0;i<5;i++){
            double dx=i==0?0:(i%2==1?.128:-.128),dy=i==0?0:i<3?.123:-.123;
            var h=c.world.raycast(new RaycastContext(eye.add(dx,dy,0),goal.add(dx,dy,0),
                    RaycastContext.ShapeType.VISUAL,RaycastContext.FluidHandling.NONE,player));
            if(h.getType()!=HitResult.Type.MISS){
                double d=eye.add(dx,dy,0).distanceTo(h.getPos())-.15;
                ratio=min(ratio,max(0,d/eye.distanceTo(goal)));
            }
        }
        if(ratio<=.42)return null;
        Vec3d place=eye.lerp(goal,ratio);
        double focus=11.0;
        HitResult aim=c.crosshairTarget;
        if(aim!=null && aim.getType()!=HitResult.Type.MISS)
            focus=MathHelper.clamp(eye.distanceTo(aim.getPos()),2.7,14);
        var ray=eye.add(axis.multiply(focus)).subtract(place);
        if(ray.lengthSquared()<.001)return null;
        return new BossStage.Shot(place,(float)toDegrees(atan2(-ray.x,ray.z)),(float)-toDegrees(atan2(ray.y,ray.horizontalLength())));
    }
    private Shoulder(){}
}
