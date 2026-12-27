package com.douluo.ui.client.mixin;

import com.douluo.ui.client.CombatHud;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.hud.ChatHud;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Move the vanilla chat origin in scaled GUI pixels, before chat's own zoom is applied. */
@Mixin(ChatHud.class)
abstract class CombatChatMixin {
    // Dual selectors keep this independent of the 1.4.1 release jar's frozen refmap.
    @ModifyConstant(method = {"render", "method_1805"}, constant = @Constant(intValue = 40),
            remap = false, require = 1, allow = 1)
    private int douluo$chatOrigin(int original) {
        return original + CombatHud.chatLift();
    }

    // Vanilla uses the same constant as a double for links, hover indicators and the queue button.
    @ModifyConstant(method = {"toChatLineY", "method_44724", "mouseClicked", "method_27146"},
            constant = @Constant(doubleValue = 40.0), remap = false, require = 2, allow = 2)
    private double douluo$chatHitTest(double original) {
        return original + CombatHud.chatLift();
    }

    // Make all history reachable by scrolling even when an expanded chat would extend above the window.
    @Inject(method = {"getHeight()I", "method_1810()I"}, at = @At("RETURN"),
            cancellable = true, remap = false, require = 1, allow = 1)
    private void douluo$fitChat(CallbackInfoReturnable<Integer> cir) {
        int lift = CombatHud.chatLift();
        if (lift == 0) return;
        var mc = MinecraftClient.getInstance();
        int available = mc.getWindow().getScaledHeight() - 40 - lift - 2;
        double scale = ((ChatHud)(Object)this).getChatScale();
        if (scale > 0 && available < cir.getReturnValueI() * scale)
            cir.setReturnValue(Math.max(18, (int)Math.floor(available / scale)));
    }
}
