package com.douluo.ui.client.mixin;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.entity.DisplayEntityRenderer;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.item.Items;
import net.minecraft.util.math.MathHelper;
import org.joml.Quaternionf;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The mount is already interpolated. Sample it rather than the decoration
 * tracker, which only catches up every eighth server tick. No entity writes. */
@Mixin(DisplayEntityRenderer.class)
abstract class BeastYawMixin {
    @Inject(method="getBillboardRotation",at=@At("HEAD"),cancellable=true)
    private void douluo$face(DisplayEntity.RenderState state, DisplayEntity entity,
                             CallbackInfoReturnable<Quaternionf> reply) {
        if(!(entity instanceof DisplayEntity.ItemDisplayEntity display)
                || !(display.getVehicle() instanceof MobEntity mob))return;
        var item=display.getStackReference(0).get();
        if(!item.isOf(Items.AMETHYST_SHARD) || !item.hasNbt())return;
        int cmd=item.getNbt().getInt("CustomModelData");
        if(cmd<6000 || cmd>6015)return;
        float dt=MinecraftClient.getInstance().getTickDelta();
        float yaw=MathHelper.lerpAngleDegrees(dt,mob.prevBodyYaw,mob.bodyYaw);
        if(Float.isFinite(yaw))reply.setReturnValue(new Quaternionf().rotationY(-yaw*((float)Math.PI/180f)));
    }
}
