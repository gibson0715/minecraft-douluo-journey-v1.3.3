package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.sound.AbstractSoundInstance;
import net.minecraft.client.sound.SoundInstance;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.util.Identifier;

/**
 * Boss 战专属 BGM（张韶涵《破茧》）。
 * 只在 Boss 战期间循环播放，离开战斗 / Boss 死亡 / 切维度 / 玩家死亡时立即停止；
 * 平时绝不播放，也不改动原版唱片机 / 环境音等其他声音。
 */
public final class BossBgmManager {
    private static final Identifier BGM_ID = new Identifier("douluo", "boss_bgm");
    private static final double BOSS_RANGE = 128.0;
    private static BossBgmSound active;

    private BossBgmManager() {
    }

    public static void tick(MinecraftClient client) {
        if (client == null) {
            return;
        }
        boolean want = shouldPlay(client);
        if (want) {
            if (active == null || !client.getSoundManager().isPlaying(active)) {
                active = new BossBgmSound();
                client.getSoundManager().play(active);
            }
        } else if (active != null) {
            client.getSoundManager().stop(active);
            active = null;
        }
    }

    public static void stop(MinecraftClient client) {
        if (client != null && active != null) {
            try {
                client.getSoundManager().stop(active);
            } catch (Throwable ignored) {
            }
        }
        active = null;
    }

    private static boolean shouldPlay(MinecraftClient client) {
        if (client.world == null || client.player == null || !client.player.isAlive()) {
            return false;
        }
        int id = BossStage.encounterId();
        if (id < 0) id = MobOverlayRenderer.getBossId();
        if (id < 0) {
            return false;
        }
        Entity e = client.world.getEntityById(id);
        if (!(e instanceof LivingEntity le) || le.isRemoved() || !le.isAlive()) {
            return false;
        }
        double maxDist = BOSS_RANGE * BOSS_RANGE;
        return client.player.squaredDistanceTo(le) <= maxDist;
    }

    private static final class BossBgmSound extends AbstractSoundInstance {
        private BossBgmSound() {
            super(BGM_ID, SoundCategory.MUSIC, SoundInstance.createRandom());
            this.volume = 1.0f;
            this.pitch = 1.0f;
            this.repeat = true;
            this.repeatDelay = 0;
            this.attenuationType = SoundInstance.AttenuationType.NONE;
            this.relative = true;
        }

        @Override
        public boolean shouldAlwaysPlay() {
            return true;
        }
    }
}
