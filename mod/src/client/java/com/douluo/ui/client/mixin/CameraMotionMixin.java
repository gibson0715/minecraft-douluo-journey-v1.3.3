package com.douluo.ui.client.mixin;

import com.douluo.ui.client.CameraMotion;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.GameRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.RotationAxis;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(GameRenderer.class)
abstract class CameraMotionMixin {
    @Inject(method="renderWorld",at=@At("HEAD"))
    private void douluo$continuousFocus(float delta,long limit,MatrixStack stack,CallbackInfo ci){
        CameraMotion.track(delta);
    }

    @Inject(method="renderWorld", at=@At(value="INVOKE", target="Lnet/minecraft/client/render/WorldRenderer;render(Lnet/minecraft/client/util/math/MatrixStack;FJZLnet/minecraft/client/render/Camera;Lnet/minecraft/client/render/GameRenderer;Lnet/minecraft/client/render/LightmapTextureManager;Lorg/joml/Matrix4f;)V", shift=At.Shift.AFTER))
    private void douluo$afterShaderComposite(float delta,long limit,MatrixStack stack,CallbackInfo ci){
        com.douluo.ui.client.SceneDirector.composite();
    }

    @Inject(method="getFov",at=@At("RETURN"),cancellable=true)
    private void douluo$accent(Camera camera,float delta,boolean changingFov,CallbackInfoReturnable<Double> result) {
        if(changingFov) result.setReturnValue(CameraMotion.fov(result.getReturnValue(),delta));
    }
    // Vanilla returns early when unhurt. Sample once per matrix, including that return.
    @Inject(method="tiltViewWhenHurt",at=@At("RETURN"))
    private void douluo$bank(MatrixStack stack,float delta,CallbackInfo ci) {
        float bank=CameraMotion.bank(delta);
        if(bank!=0)stack.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(bank));
    }
    @Inject(method="renderHand",at=@At("HEAD"),cancellable=true)
    private void douluo$hideHands(MatrixStack matrix,Camera camera,float delta,CallbackInfo ci) {
        if(com.douluo.ui.client.BossStage.filming())ci.cancel();
    }
}
