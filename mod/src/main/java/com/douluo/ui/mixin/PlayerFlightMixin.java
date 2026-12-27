package com.douluo.ui.mixin;

import com.douluo.ui.FlightManager;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.math.Vec3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(PlayerEntity.class)
abstract class PlayerFlightMixin {
    @Inject(method="travel",at=@At("HEAD"),cancellable=true)
    private void douluo$qiyuGlide(Vec3d movementInput,CallbackInfo ci){
        if(FlightManager.travel((PlayerEntity)(Object)this,movementInput))ci.cancel();
    }
}
