package com.douluo.ui.client.mixin;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.Perspective;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.WorldRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v14 客户端渲染屏蔽：第一人称视角下不渲染跟随玩家自身的武魂附体/武魂真身/元素铠甲展示实体，
 * 避免巨大的 3D 武魂模型包裹相机造成全屏遮挡；第三人称与其他玩家看到的模型不受影响。
 */
@Mixin(WorldRenderer.class)
public class WorldRendererMixin {
    @Inject(method = "renderEntity", at = @At("HEAD"), cancellable = true)
    private void douluo$hideOwnWuhunDisplayInFirstPerson(Entity entity, double cameraX, double cameraY,
                                                        double cameraZ, float tickDelta, MatrixStack matrices,
                                                        VertexConsumerProvider vertexConsumers, CallbackInfo ci) {
        if(com.douluo.ui.client.PlayerStage.render(entity,cameraX,cameraY,cameraZ,tickDelta,matrices,vertexConsumers)){
            ci.cancel();return;
        }
        if(com.douluo.ui.client.BossStage.hides(entity.getId())){ci.cancel();return;}
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player == null || mc.options.getPerspective() != Perspective.FIRST_PERSON) {
            return;
        }
        if (!(entity instanceof DisplayEntity.ItemDisplayEntity display)) {
            return;
        }
        ItemStack stack = display.getStackReference(0).get();
        if (stack == null || stack.isEmpty() || !stack.hasNbt()) {
            return;
        }
        NbtCompound nbt = stack.getNbt();
        if (nbt == null || !nbt.contains("CustomModelData")) {
            return;
        }
        int cmd = nbt.getInt("CustomModelData");
        // v15：变身武魂模型统一带 dl_wuhun_model 标签（CMD 1001..1016 为旧附体/真身/铠甲模型）
        boolean taggedForm = display.getCommandTags().contains("dl_wuhun_model");
        boolean isWuhunModel = (cmd >= 1001 && cmd <= 1016) || taggedForm;
        boolean isArmorModel = cmd >= 5301 && cmd <= 5316;
        if (!isWuhunModel && !isArmorModel) {
            return;
        }
        // 模型每 tick 传送到玩家脚底，使用较宽松的圆柱范围消除插值延迟漏判；第一人称不渲染自身模型 → 永不遮挡视野/穿模
        double dx = entity.getX() - mc.player.getX();
        double dz = entity.getZ() - mc.player.getZ();
        double dy = entity.getY() - mc.player.getY();
        double maxRadius = 3.5;
        if (dx * dx + dz * dz <= maxRadius * maxRadius && dy >= -4.0 && dy <= 8.0) {
            ci.cancel();
        }
    }
}