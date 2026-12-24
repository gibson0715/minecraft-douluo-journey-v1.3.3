package com.douluo.ui.client.mixin;

import com.douluo.ui.client.HonorTitleClient;
import com.douluo.ui.client.HonorTitleRenderer;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.PlayerEntityRenderer;
import net.minecraft.client.render.entity.model.PlayerEntityModel;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.EntityPose;
import net.minecraft.text.Text;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v32：玩家头顶荣耀称号渲染入口。
 * 当玩家拥有已册封的封号（服务端同步）且未隐身时，在 renderLabelIfPresent 头部取消原版名牌，
 * 改绘「深蓝金边铭牌 + 流光渐变 ✦ XX斗罗 ✦ + 玩家名」。其他玩家同样可见。
 */
@Mixin(PlayerEntityRenderer.class)
public abstract class PlayerEntityRendererMixin {

    @Inject(method = "renderLabelIfPresent(Lnet/minecraft/client/network/AbstractClientPlayerEntity;Lnet/minecraft/text/Text;Lnet/minecraft/client/util/math/MatrixStack;Lnet/minecraft/client/render/VertexConsumerProvider;I)V",
            at = @At("HEAD"), cancellable = true, require = 1)
    private void douluoui$renderHonorTitle(AbstractClientPlayerEntity player, Text text, MatrixStack matrices,
                                           VertexConsumerProvider vertexConsumers, int light, CallbackInfo ci) {
        try {
            String prefix = HonorTitleClient.getPrefix(player.getUuid());
            String god = HonorTitleClient.getGod(player.getUuid());
            boolean hasTitle = (prefix != null && !prefix.isEmpty()) || (god != null && !god.isEmpty());
            if (hasTitle && (!player.isInvisible() || HonorTitleClient.isTransformed(player.getUuid()))) {
                HonorTitleRenderer.render(player, text, matrices, vertexConsumers, light, prefix == null ? "" : prefix);
                ci.cancel();
            }
        } catch (Throwable ignored) {
            // 渲染异常时回退原版名牌，避免影响游戏画面
        }
    }

    /**
     * v1.3.4：模组内自研「盘膝而坐」姿势（吸收魂环时服务端把玩家 EntityPose 设为 SITTING）。
     * - 整体下沉 0.42 格，避免身体悬空；
     * - 双腿交叉盘起、双臂自然搭在膝前、头部微低，融合东方修炼入定姿态；
     * - 坐在船/矿车等载具中（hasVehicle）不套用，避免影响原版骑乘渲染。
     */
    @Inject(method = "setupTransforms(Lnet/minecraft/client/network/AbstractClientPlayerEntity;Lnet/minecraft/client/util/math/MatrixStack;FFF)V",
            at = @At("TAIL"))
    private void douluoui$meditationSittingPose(AbstractClientPlayerEntity player, MatrixStack matrices,
                                                float bodyYaw, float bodyPitch, float tickDelta, CallbackInfo ci) {
        try {
            if (player == null || player.getPose() != EntityPose.SITTING || player.hasVehicle()) {
                return;
            }
            PlayerEntityRenderer self = (PlayerEntityRenderer) (Object) this;
            PlayerEntityModel<AbstractClientPlayerEntity> model = self.getModel();
            matrices.translate(0.0, -0.42, 0.0);
            // 头部微低入定
            model.head.pitch += 0.16f;
            // 双腿盘起：大腿向前抬起并内收交叉
            model.rightLeg.pitch = -1.42f;
            model.rightLeg.yaw = 0.92f;
            model.rightLeg.roll = 0.22f;
            model.leftLeg.pitch = -1.42f;
            model.leftLeg.yaw = -0.92f;
            model.leftLeg.roll = -0.22f;
            // 双臂自然下垂搭在膝前
            model.rightArm.pitch = -0.62f;
            model.rightArm.yaw = 0.18f;
            model.rightArm.roll = -0.36f;
            model.leftArm.pitch = -0.62f;
            model.leftArm.yaw = -0.18f;
            model.leftArm.roll = 0.36f;
        } catch (Throwable ignored) {
        }
    }
}