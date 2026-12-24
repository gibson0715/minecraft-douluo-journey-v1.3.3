package com.douluo.ui.mixin;

import com.douluo.ui.SoulBeastManager;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.MobEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v26 魂兽中立化：
 * 在 MobEntity.setTarget 头部拦截——中立魂兽（dl_soulbeast 且不在敌对名单、且未被玩家激怒）拒绝锁定任何目标，
 * 因此原版僵尸/蜘蛛/疣猪兽/劫掠兽的索敌 AI 全部失效，只有玩家主动攻击它们才会反击；
 * 天然敌对种（人面魔蛛、冰原冰蝎、暗金恐爪熊、地穴蛛皇、噬魂妖花）、Boss 与非魂兽实体不受影响。
 */
@Mixin(MobEntity.class)
public abstract class MobEntityMixin {
    @Inject(method = "setTarget", at = @At("HEAD"), cancellable = true)
    private void douluo$neutralSoulBeastGate(LivingEntity target, CallbackInfo ci) {
        if (target == null) return;
        try {
            MobEntity self = (MobEntity) (Object) this;
            if (!SoulBeastManager.isTargetAllowed(self, target)) {
                ci.cancel();
            }
        } catch (Throwable ignored) {
        }
    }

    /**
     * v26：激怒到期（30 秒）后，中立魂兽自动放弃已经锁定的目标，恢复中立状态。
     * 每 tick 尾部只做一次轻量判断（目标为空直接跳过，几乎零开销）。
     */
    @Inject(method = "tick", at = @At("TAIL"))
    private void douluo$dropExpiredProvoke(CallbackInfo ci) {
        try {
            MobEntity self = (MobEntity) (Object) this;
            LivingEntity t = self.getTarget();
            if (t != null && !SoulBeastManager.isTargetAllowed(self, t)) {
                self.setTarget(null);
            }
        } catch (Throwable ignored) {
        }
    }
}