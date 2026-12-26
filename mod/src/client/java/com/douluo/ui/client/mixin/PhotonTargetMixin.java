package com.douluo.ui.client.mixin;

import com.douluo.ui.client.PhotonTargetGuard;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets="com.lowdragmc.photon.client.postprocessing.BloomEffect",remap=false)
abstract class PhotonTargetMixin {
    @Inject(method="resetBloomTarget(II)V",at=@At("HEAD"),require=0,remap=false)
    private static void douluo$beforeRebuild(int width,int height,CallbackInfo ci){
        PhotonTargetGuard.detachBorrowedAttachment();
    }
}
