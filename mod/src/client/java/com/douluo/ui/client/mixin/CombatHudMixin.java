package com.douluo.ui.client.mixin;

import com.douluo.ui.client.CombatHud;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.hud.InGameHud;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * V1.4.1 双模式：战斗态接管原版 HUD 底部。
 * 隐藏：快捷栏（renderHotbar）、经验条与等级数字（renderExperienceBar）、手持物品名（renderHeldItemTooltip）；
 * 同时把 renderStatusBars 里 `scaledHeight - 39` 的心/护甲/吸收行整体上移 CombatHud.lift() 像素，
 * 让出原快捷栏位置给单行魂技和左右面板。状态效果图标（右上角）、Boss 血条等一律不动。
 */
@Mixin(InGameHud.class)
abstract class CombatHudMixin {
    @Inject(method = "renderHotbar", at = @At("HEAD"), cancellable = true)
    private void douluo$hideHotbar(float tickDelta, DrawContext context, CallbackInfo ci) {
        if (CombatHud.active()) ci.cancel();
    }

    @Inject(method = "renderExperienceBar", at = @At("HEAD"), cancellable = true)
    private void douluo$hideExperience(DrawContext context, int x, CallbackInfo ci) {
        if (CombatHud.active()) ci.cancel();
    }

    @Inject(method = "renderHeldItemTooltip", at = @At("HEAD"), cancellable = true)
    private void douluo$hideHeldItemName(DrawContext context, CallbackInfo ci) {
        if (CombatHud.active()) ci.cancel();
    }

    @ModifyConstant(method = "renderStatusBars", constant = @Constant(intValue = 39))
    private int douluo$liftStatusBars(int original) {
        return original + CombatHud.lift();
    }

    // The frozen refmap does not include this extra target. Keep the named and 1.20.1 intermediary selectors.
    @ModifyConstant(method = {"render", "method_1753"}, constant = @Constant(intValue = 68),
            remap = false, require = 1, allow = 1)
    private int douluo$actionMessage(int original) {
        return original + CombatHud.actionLift();
    }
}
