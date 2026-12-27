package com.douluo.ui.client.mixin;

import com.douluo.ui.client.DouluoUiClient;
import net.minecraft.client.Mouse;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v14 魂技左侧栏 / v1.3.1 魂骨技侧栏：长按 R 或 B 打开侧栏时拦截鼠标滚轮，
 * 用于上下滚动选择栏位，同时阻止原版滚轮切换快捷栏。
 */
@Mixin(Mouse.class)
public class MouseScrollMixin {
    @Inject(method = "onMouseScroll", at = @At("HEAD"), cancellable = true)
    private void douluo$captureSkillSidebarScroll(long window, double horizontal, double vertical, CallbackInfo ci) {
        if (DouluoUiClient.isWheelOpen() || DouluoUiClient.isSoulBoneWheelOpen()) {
            DouluoUiClient.onMouseScroll(vertical);
            ci.cancel();
        } else if (com.douluo.ui.client.CombatHud.combat()) {
            // V1.4.1 双模式：战斗态禁滚轮切槽（快捷栏槽位锁定，滚轮不再切换，也不会让武魂外观消失）
            ci.cancel();
        }
    }
}