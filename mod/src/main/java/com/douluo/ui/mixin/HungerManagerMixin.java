package com.douluo.ui.mixin;

import net.minecraft.entity.player.HungerManager;
import net.minecraft.entity.player.PlayerEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v34 饱食度锁定：玩家永远保持满饱食度（20）与满饱和度（20），且不再累积消耗度。
 * <p>
 * 1) 拦截 {@code addExhaustion}：奔跑、跳跃、攻击、自然回血、饥饿效果等产生的消耗度全部无效；
 * 2) 在 {@code update} 末尾强制写回 foodLevel=20 / saturationLevel=20 / exhaustion=0，
 *    覆盖旧存档低饱食度、吃腐肉/蜘蛛眼、被指令改低饱食度等所有情况。
 * 该 Mixin 同时作用于服务端与客户端，服务端会在数值变化时正常同步 HUD。
 */
@Mixin(HungerManager.class)
public class HungerManagerMixin {
    @Inject(method = "addExhaustion", at = @At("HEAD"), cancellable = true)
    private void douluo$lockExhaustion(float amount, CallbackInfo ci) {
        ci.cancel();
    }

    @Inject(method = "update", at = @At("TAIL"))
    private void douluo$lockFullHunger(PlayerEntity player, CallbackInfo ci) {
        HungerManager self = (HungerManager) (Object) this;
        if (self.getFoodLevel() != 20) {
            self.setFoodLevel(20);
        }
        // V1.5.0 审计 P1-2：饱和度固定为 0 —— 饱食度仍锁 20 不会挨饿，但不再触发自然回血（此前 20 饱和度 = 白嫖 2HP/s）
        if (self.getSaturationLevel() != 0.0f) {
            self.setSaturationLevel(0.0f);
        }
        if (self.getExhaustion() != 0.0f) {
            self.setExhaustion(0.0f);
        }
    }
}