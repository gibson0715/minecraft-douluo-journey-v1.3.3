package com.douluo.ui.client.mixin;

import net.minecraft.client.Mouse;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/**
 * v13 魂技轮盘灵敏度修复：直接读取鼠标原始移动增量（cursorDeltaX/Y），
 * 不再依赖被锁定的 GUI 光标坐标，因此不需要大幅拉动视角即可选中魂技。
 */
@Mixin(Mouse.class)
public interface MouseAccessor {
    @Accessor("cursorDeltaX")
    double getCursorDeltaX();

    @Accessor("cursorDeltaY")
    double getCursorDeltaY();
}