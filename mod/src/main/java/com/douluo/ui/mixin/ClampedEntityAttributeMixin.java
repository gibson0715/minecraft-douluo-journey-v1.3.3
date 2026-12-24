package com.douluo.ui.mixin;

import net.minecraft.entity.attribute.ClampedEntityAttribute;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * V1.2.5 Boss 25 倍血量支持：原版 generic.max_health 的属性上限被硬编码为 1024，
 * 导致 8500~27500 血量的 Boss 生成时被强制截断为 1024。
 * V1.3.1 多人血量：最高 18 万 × 8 人 = 144 万，旧上限 65536 会把 2 人及以上战斗强制截断，
 * 这里把 max_health 的属性上限放宽到 2000 万，不影响移速、攻击力等其他属性。
 */
@Mixin(ClampedEntityAttribute.class)
public class ClampedEntityAttributeMixin {
    @Shadow
    @Final
    @Mutable
    private double maxValue;

    @Inject(method = "<init>", at = @At("RETURN"))
    private void douluo$raiseMaxHealthCap(String translationKey, double fallback, double min, double max, CallbackInfo ci) {
        if ("attribute.name.generic.max_health".equals(translationKey) && this.maxValue < 20000000.0D) {
            this.maxValue = 20000000.0D;
        }
    }
}