package com.douluo.ui.client.mixin;

import com.douluo.ui.client.CombatHud;
import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.Vec2f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Optional Combat Roll 1.3.3 compatibility. No link to the mod's classes or config objects. */
@Pseudo
@Mixin(targets = "net.combatroll.client.gui.HudRenderHelper", remap = false)
abstract class CombatRollHudMixin {
    // Only replace the local drawOffset, never the saved widget offset. A different local layout opts out.
    @ModifyVariable(method = "render", at = @At("STORE"), name = "drawOffset", remap = false, require = 0)
    private static Vec2f douluo$rollOffset(Vec2f original) {
        if (original == null || original.x != 108f || original.y != -12f || !CombatHud.active())
            return original;
        // Leave room for four 15px arrows, staggered by 8px, and the key label on the left.
        int half = MinecraftClient.getInstance().getWindow().getScaledWidth() / 2;
        return CombatHud.rollOffset(half);
    }
}
