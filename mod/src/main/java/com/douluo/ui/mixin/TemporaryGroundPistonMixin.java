package com.douluo.ui.mixin;

import com.douluo.ui.CombatGround;
import net.minecraft.block.BlockState;
import net.minecraft.block.PistonBlock;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(PistonBlock.class)
abstract class TemporaryGroundPistonMixin {
    @Inject(method="isMovable",at=@At("HEAD"),cancellable=true)
    private static void douluo$reserve(BlockState state,World world,BlockPos at,Direction moving,
                                       boolean destroy,Direction side,CallbackInfoReturnable<Boolean> result){
        if(world instanceof ServerWorld sw && CombatGround.locked(sw,at))result.setReturnValue(false);
    }
}
