package com.douluo.ui.client.mixin;

import com.douluo.ui.client.CombatHud;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffect;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * V1.4.1 双模式：战斗态隐藏 Xaero's Minimap 小地图（no_minimap 效果路线，不改 Xaero 任何配置）。
 * Xaero 在 MinimapRenderer.render 开头检查 player.hasStatusEffect(xaerominimap:no_minimap)；
 * 这里只在客户端把战斗态的这次查询伪装为 true：纯派生状态、不落盘、退出战斗态立刻恢复，
 * 且因为不是真实施加的效果，不会在背包/右上角冒出状态图标。
 */
@Mixin(LivingEntity.class)
abstract class CombatNoMinimapMixin {
    @Inject(method = "hasStatusEffect", at = @At("HEAD"), cancellable = true)
    private void douluo$combatNoMinimap(StatusEffect effect, CallbackInfoReturnable<Boolean> cir) {
        if (effect == null || !CombatHud.combat()) return;
        if (effect == CombatHud.noMinimapEffect()) cir.setReturnValue(true);
    }
}