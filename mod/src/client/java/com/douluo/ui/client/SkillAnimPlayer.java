package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.entity.Entity;
import net.minecraft.util.Identifier;

import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * v1.3.3：把 ACT-03 动作草稿（160 份 playerAnimator JSON，命名空间 dl_motion，dl_XX_YY 对应武魂 X 第 Y 技）
 * 在服务端发出“已受理施法”包后，于客户端播放到对应玩家身上。
 *
 * 采用反射调用 playerAnimator，避免把第三方模组变成硬依赖：未安装 playerAnimator 或资源包时静默跳过，不影响进服。
 */
public final class SkillAnimPlayer {
    private SkillAnimPlayer() {}

    private static final Map<UUID, Object> LAYERS = new HashMap<>();
    private static final Map<UUID, Object> STACKS = new HashMap<>();
    private static volatile boolean disabled = false;

    public static void play(MinecraftClient client, int entityId, int wid, int slot) {
        if (disabled || client == null || client.world == null) {
            return;
        }
        if (wid < 1 || wid > 16 || slot < 1 || slot > 10) {
            return;
        }
        Entity e = client.world.getEntityById(entityId);
        if (!(e instanceof AbstractClientPlayerEntity player)) {
            return;
        }
        try {
            String animName = String.format("dl_%02d_%02d", wid, slot);
            Class<?> regC = Class.forName("dev.kosmx.playerAnim.minecraftApi.PlayerAnimationRegistry");
            Object anim = regC.getMethod("getAnimation", Identifier.class)
                    .invoke(null, new Identifier("dl_motion", animName));
            if (anim == null) {
                return;
            }
            Class<?> kaC = Class.forName("dev.kosmx.playerAnim.core.data.KeyframeAnimation");
            Class<?> iaC = Class.forName("dev.kosmx.playerAnim.api.layered.IAnimation");
            Class<?> kpC = Class.forName("dev.kosmx.playerAnim.api.layered.KeyframeAnimationPlayer");
            Object kp = kpC.getConstructor(kaC).newInstance(anim);

            Class<?> accessC = Class.forName("dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess");
            Object stack = accessC.getMethod("getPlayerAnimLayer", net.minecraft.entity.player.PlayerEntity.class)
                    .invoke(null, player);
            if (stack == null) {
                return;
            }
            Object layer = LAYERS.get(player.getUuid());
            if (layer == null || STACKS.get(player.getUuid()) != stack) {
                Class<?> mlC = Class.forName("dev.kosmx.playerAnim.api.layered.ModifierLayer");
                layer = mlC.getConstructor().newInstance();
                Method add = stack.getClass().getMethod("addAnimLayer", int.class, iaC);
                add.invoke(stack, 0, layer);
                LAYERS.put(player.getUuid(), layer);
                STACKS.put(player.getUuid(), stack);
            }
            Method set = layer.getClass().getMethod("setAnimation", iaC);
            set.invoke(layer, kp);
        } catch (ClassNotFoundException nf) {
            // 未安装 playerAnimator：不影响正常游戏
            disabled = true;
        } catch (Throwable ignored) {
        }
    }

    public static void clear() {
        LAYERS.clear();
        STACKS.clear();
    }
}