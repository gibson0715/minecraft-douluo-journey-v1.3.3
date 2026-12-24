package com.douluo.ui.mixin;

import com.douluo.ui.SoulBeastManager;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.SpawnHelper;
import net.minecraft.world.chunk.WorldChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v14 魂兽生态替换：在主世界魂兽出没区域（原版野外、星斗大森林含中心湖、猎魂森林、落日森林含冰火两仪眼、极北之地）
 * 取消原版生物自然生成，改由 SoulBeastManager 生成 16 种 S 级精模魂兽。
 */
@Mixin(SpawnHelper.class)
public class SpawnHelperMixin {
    @Inject(method = "spawn(Lnet/minecraft/server/world/ServerWorld;Lnet/minecraft/world/chunk/WorldChunk;Lnet/minecraft/world/SpawnHelper$Info;ZZZ)V",
            at = @At("HEAD"), cancellable = true)
    private static void douluo$replaceVanillaSpawns(ServerWorld world, WorldChunk chunk, SpawnHelper.Info info,
                                                    boolean spawnAnimals, boolean spawnMonsters, boolean rare,
                                                    CallbackInfo ci) {
        try {
            if (SoulBeastManager.shouldSuppressVanillaSpawns(world, chunk)) {
                ci.cancel();
            }
        } catch (Throwable ignored) {
        }
    }
}