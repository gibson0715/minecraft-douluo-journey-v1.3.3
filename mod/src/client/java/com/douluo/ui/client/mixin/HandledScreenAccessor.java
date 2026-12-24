package com.douluo.ui.client.mixin;

import net.minecraft.client.gui.screen.ingame.HandledScreen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** 读取原版 HandledScreen 的 GUI 左上角坐标（供背包界面魂导器槽位定位）。 */
@Mixin(HandledScreen.class)
public interface HandledScreenAccessor {
    @Accessor("x")
    int douluo$getX();

    @Accessor("y")
    int douluo$getY();
}