package com.douluo.ui.mixin;

import com.douluo.ui.SoulBeastManager;
import net.minecraft.entity.ai.brain.Brain;
import net.minecraft.entity.ai.brain.MemoryModuleType;
import net.minecraft.entity.mob.ZoglinEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v26 中立魂兽（脑力 AI 载体 ZoglinFix）：
 * 曼陀罗蛇 / 幽冥狼 / 地熊 / 冰原雪狐 / 疾风狼 等魂兽使用僵尸疣猪兽（Zoglin）作为碰撞与承伤载体，
 * 但 Zoglin 是「Brain 记忆驱动」生物——它不走 MobEntity.setTarget，而是把攻击目标写进
 * MemoryModuleType.ATTACK_TARGET，所以 MobEntityMixin 里的 setTarget 拦截对它无效。
 * 这里在 tickBrain 前后把未激怒的中立魂兽的 ATTACK_TARGET 记忆清空：
 * 空闲时完全不索敌、不攻击；被玩家打中激怒（SoulBeastManager.isProvoked）后不再清空，脑子自然会反击。
 */
@Mixin(ZoglinEntity.class)
public abstract class ZoglinEntityMixin {
    @Inject(method = "tickBrain", at = @At("HEAD"))
    private void douluo$neutralForgetAttackTargetHead(CallbackInfo ci) {
        douluo$forgetIfNeutral();
    }

    @Inject(method = "tickBrain", at = @At("TAIL"))
    private void douluo$neutralForgetAttackTargetTail(CallbackInfo ci) {
        douluo$forgetIfNeutral();
    }

    private void douluo$forgetIfNeutral() {
        try {
            ZoglinEntity self = (ZoglinEntity) (Object) this;
            if (!self.getCommandTags().contains("dl_soulbeast")) return;
            if (SoulBeastManager.isHostileSpecies(self)) return;
            if (SoulBeastManager.isProvoked(self)) return;
            Brain<ZoglinEntity> brain = self.getBrain();
            if (brain.hasMemoryModule(MemoryModuleType.ATTACK_TARGET)) {
                brain.forget(MemoryModuleType.ATTACK_TARGET);
            }
        } catch (Throwable ignored) {
        }
    }
}