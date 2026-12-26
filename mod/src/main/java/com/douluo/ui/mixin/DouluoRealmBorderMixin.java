package com.douluo.ui.mixin;

import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.World;
import net.minecraft.world.border.WorldBorder;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * V1.4.0 方案 B：斗罗独立维度（Boss 战场 / 海神领域 / 神域等）不受主世界 10240 世界边界影响。
 *
 * <p>主世界 / 下界 / 末地保持真实边界；任何 {@code douluo:*} 命名空间的独立维度返回一个 6000 万格、
 * 零伤害的安全边界。这样既不会在进入 Boss 战场时被 outsideBorder 秒杀，也不会限制翻滚与走位。</p>
 */
@Mixin(World.class)
abstract class DouluoRealmBorderMixin {
    @Unique
    private static final WorldBorder DOULUO_SAFE_BORDER = createSafeBorder();

    @Unique
    private static WorldBorder createSafeBorder() {
        WorldBorder border = new WorldBorder();
        border.setCenter(0.0D, 0.0D);
        border.setSize(59_999_968.0D);
        border.setDamagePerBlock(0.0D);
        border.setWarningBlocks(0);
        border.setWarningTime(0);
        return border;
    }

    @Inject(method = "getWorldBorder", at = @At("HEAD"), cancellable = true)
    private void douluo$useSafeRealmBorder(CallbackInfoReturnable<WorldBorder> cir) {
        World self = (World) (Object) this;
        if (self instanceof ServerWorld serverWorld
                && "douluo".equals(serverWorld.getRegistryKey().getValue().getNamespace())) {
            cir.setReturnValue(DOULUO_SAFE_BORDER);
        }
    }
}