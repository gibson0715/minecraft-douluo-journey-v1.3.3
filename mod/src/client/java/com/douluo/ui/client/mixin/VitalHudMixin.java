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
    @Inject(method="render",at=@At("HEAD"),cancellable=true)
    private void douluo$film(DrawContext dc,float delta,CallbackInfo ci){
        if(com.douluo.ui.client.BossStage.cinematicHud(dc,delta))ci.cancel();
    }
    @org.spongepowered.asm.mixin.injection.ModifyConstant(method="render",
            constant=@org.spongepowered.asm.mixin.injection.Constant(intValue=68,ordinal=0),require=0)
    private int douluo$messageAboveMeters(int pixels) {
        return VitalHud.enabled() ? 89 : pixels;
    }
    // Reserve three compact rows below vanilla armour regardless of max HP. Do not touch hunger/air.
    @ModifyArg(method="renderStatusBars",at=@At(value="INVOKE",
            target="Lnet/minecraft/util/math/MathHelper;ceil(F)I",ordinal=2),index=0)
    private float douluo$rows(float vanilla) { return VitalHud.enabled()?3:vanilla; }

    @Inject(method="renderHealthBar",at=@At("HEAD"),cancellable=true)
    private void douluo$bars(DrawContext dc,PlayerEntity player,int x,int y,int lines,int offset,
                             float max,int health,int last,int absorption,boolean blink,CallbackInfo ci) {
        if(!VitalHud.enabled())return;
        VitalHud.draw(dc,player,x,y);
        ci.cancel();
    }
}
