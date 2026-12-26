package com.douluo.ui.mixin;

import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * V1.4.0 御气飞行：保留双击空格起飞的便利，但不再像创造模式那样在空中「走路」。
 * 在飞行且按住前进时把水平速度平滑牵引到视线方向（带惯性上限与俯仰滑翔），客户端/服务端执行同一逻辑保持同步。
 */
@Mixin(PlayerEntity.class)
abstract class PlayerFlightMixin {
    private static final double DOULUO_MAX_GLIDE = 1.16D;

    @Inject(method = "travel", at = @At("TAIL"))
    private void douluo$qiyuGlide(Vec3d movementInput, CallbackInfo ci) {
        PlayerEntity self = (PlayerEntity) (Object) this;
        if (self.getWorld() == null) return;
        if (!self.getAbilities().flying || self.isCreative() || self.isSpectator()
                || self.hasVehicle() || self.isFallFlying()) return;
        if (self.isTouchingWater() || self.isSwimming()) return;
        float forward = (float) movementInput.z;
        if (forward <= 0.05F || self.isSneaking()) return;

        Vec3d look = self.getRotationVector();
        Vec3d v = self.getVelocity();
        double targetX = look.x * 1.12D;
        double targetZ = look.z * 1.12D;
        double targetY = Math.abs(movementInput.y) < 0.02D
                ? MathHelper.clamp(look.y * 0.90D, -0.55D, 0.55D) : v.y;

        double nx = v.x + (targetX - v.x) * 0.12D;
        double nz = v.z + (targetZ - v.z) * 0.12D;
        double horizontal = Math.hypot(nx, nz);
        if (horizontal > DOULUO_MAX_GLIDE) {
            double k = DOULUO_MAX_GLIDE / horizontal;
            nx *= k;
            nz *= k;
        }
        double ny = v.y + (targetY - v.y) * 0.10D;
        self.setVelocity(nx, ny, nz);
        self.velocityModified = true;
    }
}