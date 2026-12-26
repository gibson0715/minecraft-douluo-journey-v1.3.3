package com.douluo.ui.mixin;

import com.douluo.ui.ArenaAtlas;
import net.minecraft.world.ChunkRegion;
import net.minecraft.world.chunk.Chunk;
import net.minecraft.world.gen.StructureAccessor;
import net.minecraft.world.gen.chunk.FlatChunkGenerator;
import net.minecraft.world.gen.noise.NoiseConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(FlatChunkGenerator.class)
abstract class ArenaSurfaceMixin {
    @Inject(method="buildSurface",at=@At("TAIL"))
    private void douluo$arena(ChunkRegion region, StructureAccessor structures, NoiseConfig noise, Chunk chunk, CallbackInfo ci){
        ArenaAtlas.generate(region.toServerWorld(),chunk);
    }
}
