package com.douluo.ui.mixin;

import com.douluo.ui.RealmBorder;
import net.minecraft.world.World;
import net.minecraft.world.border.WorldBorder;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Keep Douluo realm borders isolated on both sides of a dimension transfer. */
@Mixin(World.class)
abstract class DouluoRealmBorderMixin {
    @Unique private WorldBorder douluo$realmBorder;

    @Inject(method = "getWorldBorder", at = @At("HEAD"), cancellable = true)
    private void douluo$useSafeRealmBorder(CallbackInfoReturnable<WorldBorder> cir) {
        World self = (World) (Object) this;
        if ("douluo".equals(self.getRegistryKey().getValue().getNamespace())) {
            if (douluo$realmBorder == null) douluo$realmBorder = new RealmBorder();
            cir.setReturnValue(douluo$realmBorder);
        }
    }
}
