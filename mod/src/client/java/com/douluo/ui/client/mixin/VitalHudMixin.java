package com.douluo.ui.client.mixin;

import com.douluo.ui.client.VitalHud;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.hud.InGameHud;
import net.minecraft.entity.player.PlayerEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(InGameHud.class)
abstract class VitalHudMixin {
    // Do not cancel InGameHud.render. Chat, debug, status effects and Fabric callbacks continue.
    // The offline package reuses a frozen refmap. Include both 1.20.1 names for these extra targets.
    @Inject(method={"renderHotbar","method_1759","renderCrosshair","method_1736",
            "renderExperienceBar","method_1754","renderHeldItemTooltip","method_1749",
            "renderMountJumpBar","method_1752","renderMountHealth","method_1741"},
            at=@At("HEAD"),cancellable=true,remap=false,require=6)
    private void douluo$letterbox(CallbackInfo ci){
        if(VitalHud.film())ci.cancel();
    }

    @Inject(method="renderStatusBars",at=@At("HEAD"),cancellable=true)
    private void douluo$filmBars(DrawContext dc,CallbackInfo ci){
        if(VitalHud.film() || com.douluo.ui.client.CombatHud.survival(dc))ci.cancel();
    }

    // The new life panel sits outside the survival rows. Vanilla armour keeps its usual position.
    @ModifyArg(method="renderStatusBars",at=@At(value="INVOKE",
            target="Lnet/minecraft/util/math/MathHelper;ceil(F)I",ordinal=2),index=0)
    private float douluo$rows(float vanilla) { return VitalHud.enabled()?1:vanilla; }

    @Inject(method="renderHealthBar",at=@At("HEAD"),cancellable=true)
    private void douluo$bars(DrawContext dc,PlayerEntity player,int x,int y,int lines,int offset,
                             float max,int health,int last,int absorption,boolean blink,CallbackInfo ci) {
        if(!VitalHud.enabled())return;
        VitalHud.draw(dc,player,x,y);
        ci.cancel();
    }
}
