package com.douluo.ui.client.mixin;

import com.douluo.ui.client.HonorTitleClient;
import com.douluo.ui.client.HonorTitleRenderer;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.PlayerEntityRenderer;
import net.minecraft.client.util.math.MatrixStack;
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
}