package com.douluo.ui.mixin;

import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.SlimeEntity;
import net.minecraft.world.World;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * v23 修复 Boss 死亡后分裂出“小号泰坦巨猿 / 天青牛蟒”残影：
 * Boss 载体（泰坦巨猿、天青牛蟒等）在原版里是 Size 40 的岩浆怪（SlimeEntity）。
 * 原版 SlimeEntity.remove 在死亡时会按体型分裂出 3~4 只小岩浆怪，CustomName 与 NoAI 会被复制，
 * 但命令 Tags（dl_boss / dl_boss_*）不会复制，于是 arena 里残留一堆带 Boss 名牌、不会动也不会攻击的小岩浆怪。
 * 这里在 SlimeEntity.remove 里拦截唯一的 World.spawnEntity 调用：只要本体带有 dl_ 前缀的命令标签（Boss / 魂兽载体），
 * 就不允许分裂；普通野生岩浆怪不受影响，照常分裂。
 */
@Mixin(SlimeEntity.class)
public abstract class SlimeEntityMixin {
    @Redirect(
            method = "remove",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/World;spawnEntity(Lnet/minecraft/entity/Entity;)Z")
    )
    private boolean douluo$preventBossSplit(World world, Entity entity) {
        try {
            LivingEntity self = (LivingEntity) (Object) this;
            for (String t : self.getCommandTags()) {
                if (t.startsWith("dl_")) {
                    return false;
                }
            }
        } catch (Throwable ignored) {
        }
        return world.spawnEntity(entity);
    }
}