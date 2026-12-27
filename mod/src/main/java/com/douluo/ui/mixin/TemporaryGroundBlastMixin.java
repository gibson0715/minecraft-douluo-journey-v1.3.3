package com.douluo.ui.mixin;

import com.douluo.ui.CombatGround;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.World;
import net.minecraft.world.explosion.Explosion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Explosion.class)
abstract class TemporaryGroundBlastMixin {
    @Accessor("world") protected abstract World douluo$getWorld();
    @Inject(method="affectWorld",at=@At("HEAD"))
    private void douluo$protect(boolean particles,CallbackInfo ci){
        if(douluo$getWorld() instanceof ServerWorld sw){
            var blast=(Explosion)(Object)this;
            blast.getAffectedBlocks().removeIf(pos->CombatGround.locked(sw,pos));
        }
    }
}
