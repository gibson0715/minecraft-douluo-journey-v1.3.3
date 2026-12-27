package com.douluo.ui.client.mixin;

import com.douluo.ui.client.HonorTitleClient;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.option.Perspective;
import net.minecraft.client.render.entity.LivingEntityRenderer;
import net.minecraft.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * v32.1 修复「自己册封后看不到自己头顶称号」：
 * 原版 LivingEntityRenderer.hasLabel 对「摄像机实体（自己）」永远返回 false（除旁观等特殊情况），
 * 因此单人/第三人称下自己的名牌根本不会进入渲染流程，头顶封号自然不显示。
 * 这里在 hasLabel 返回 false 时，对「拥有封号 + 第三人称视角 + HUD 开启 + 未被隐身」的自己放行，
 * 之后仍由 PlayerEntityRendererMixin 拦截名牌并绘制荣耀称号牌。
 */
@Mixin(LivingEntityRenderer.class)
public abstract class LivingEntityRendererMixin {

    @Inject(method = "hasLabel(Lnet/minecraft/entity/LivingEntity;)Z", at = @At("RETURN"),
            cancellable = true, require = 1)
    private void douluoui$showOwnHonorLabel(LivingEntity entity, CallbackInfoReturnable<Boolean> cir) {
        if (cir.getReturnValueZ() || !(entity instanceof AbstractClientPlayerEntity player)) return;
        MinecraftClient mc=MinecraftClient.getInstance();
        if (mc.player==null || !MinecraftClient.isHudEnabled() || player.isSpectator()) return;
        boolean transformed=HonorTitleClient.isTransformed(player.getUuid());
        // Respect vanilla's visibility, range and team rules for other players.
        if (player!=mc.player || mc.options.getPerspective()==Perspective.FIRST_PERSON
                || mc.getCameraEntity()!=player || !HonorTitleClient.hasTitle(player.getUuid())) return;
        if (player.isInvisibleTo(mc.player) && !transformed) return;
        cir.setReturnValue(true);
    }
}