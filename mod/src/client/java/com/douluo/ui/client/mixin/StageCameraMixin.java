package com.douluo.ui.client.mixin;

import com.douluo.ui.client.BossStage;
import net.minecraft.client.render.Camera;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.BlockView;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Camera.class)
abstract class StageCameraMixin {
    @Shadow private boolean thirdPerson;
    @Shadow protected abstract void setPos(Vec3d position);
    @Shadow protected abstract void setRotation(float yaw,float pitch);
    @Inject(method="update",at=@At("TAIL"))
    private void douluo$shot(BlockView world,Entity focus,boolean third,boolean inverse,float delta,CallbackInfo ci){
        Camera camera=(Camera)(Object)this;
        if(!third || inverse)com.douluo.ui.client.Shoulder.leave();
        var shoulder=third && !inverse?com.douluo.ui.client.Shoulder.offset(camera,focus,delta):null;
        var live=shoulder!=null?shoulder:new BossStage.Shot(camera.getPos(),camera.getYaw(),camera.getPitch());
        var shot=BossStage.shot(delta,live);
        if(shot==null)shot=shoulder;
        if(shot==null)return;
        // During the first and final centimetres of a first-person dissolve the
        // camera can still be inside the head. Keep the local model hidden there.
        thirdPerson=third || shot.position().squaredDistanceTo(focus.getCameraPosVec(delta))>.24;
        setRotation(shot.yaw(),shot.pitch());
        setPos(shot.position());
    }
}
