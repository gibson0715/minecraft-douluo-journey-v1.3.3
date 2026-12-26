package com.douluo.ui.client.mixin;

import com.douluo.ui.client.PlayerStage;
import net.minecraft.client.network.ClientPlayerEntity;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.item.HeldItemRenderer;
import net.minecraft.client.util.math.MatrixStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(HeldItemRenderer.class)
abstract class FirstPersonRigMixin {
    @Inject(method="renderItem(FLnet/minecraft/client/util/math/MatrixStack;Lnet/minecraft/client/render/VertexConsumerProvider$Immediate;Lnet/minecraft/client/network/ClientPlayerEntity;I)V",
            at=@At("HEAD"),cancellable=true)
    private void douluo$hands(float delta,MatrixStack stack,VertexConsumerProvider.Immediate buffers,ClientPlayerEntity player,int light,CallbackInfo ci){
        if(PlayerStage.first(player,delta,stack,buffers,light))ci.cancel();
    }
}
