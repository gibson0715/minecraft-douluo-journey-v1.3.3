package com.douluo.ui;

import net.minecraft.entity.attribute.EntityAttribute;
import net.minecraft.entity.attribute.EntityAttributeInstance;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;

import java.util.UUID;

/**
 * V1.3.1 神位系统服务端加成：
 * - 完成任意神位考验（dl_god_done=1）后，生命 / 攻击 / 护甲 / 韧性 / 移速 全部 +30%；
 * - 用固定 UUID 的属性修饰符，重复 tick 不会叠加；未成神或重置神位后自动移除。
 * - 神位名称（dl_god_id）由 HonorTitleManager 同步给客户端，头顶在封号前显示金色「海神 · 渐渐斗罗」等。
 */
public final class GodManager {
    private static final UUID HP_UUID = UUID.fromString("6f0d0001-7a31-4d77-8c3a-2b5e6a1a0001");
    private static final UUID ATK_UUID = UUID.fromString("6f0d0001-7a31-4d77-8c3a-2b5e6a1a0002");
    private static final UUID ARMOR_UUID = UUID.fromString("6f0d0001-7a31-4d77-8c3a-2b5e6a1a0003");
    private static final UUID TOUGH_UUID = UUID.fromString("6f0d0001-7a31-4d77-8c3a-2b5e6a1a0004");
    private static final UUID SPEED_UUID = UUID.fromString("6f0d0001-7a31-4d77-8c3a-2b5e6a1a0005");
    private static final UUID KB_UUID = UUID.fromString("6f0d0001-7a31-4d77-8c3a-2b5e6a1a0006");
    private static final double BONUS = 0.30;
    private static final String NAME = "神位·全属性+30%";

    private GodManager() {
    }

    public static final String[] GOD_NAMES = {"", "海神", "修罗神", "天使神", "罗刹神", "食神", "九彩神女"};

    public static int godId(Scoreboard sb, ServerPlayerEntity p) {
        int id = GrowthManager.readScore(sb, p, "dl_god_id");
        if (id <= 0 && GrowthManager.readScore(sb, p, "dl_god_done") >= 1) {
            if (p.getCommandTags().contains("dl_god_seagod")) id = 1;
        }
        return Math.max(0, Math.min(6, id));
    }

    public static String godName(Scoreboard sb, ServerPlayerEntity p) {
        return GOD_NAMES[godId(sb, p)];
    }

    public static void tick(MinecraftServer server) {
        if (server == null || server.getTicks() % 20 != 0) {
            return;
        }
        Scoreboard sb = server.getScoreboard();
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            boolean done = GrowthManager.readScore(sb, p, "dl_god_done") >= 1;
            apply(p, EntityAttributes.GENERIC_MAX_HEALTH, HP_UUID, done);
            apply(p, EntityAttributes.GENERIC_ATTACK_DAMAGE, ATK_UUID, done);
            apply(p, EntityAttributes.GENERIC_ARMOR, ARMOR_UUID, done);
            apply(p, EntityAttributes.GENERIC_ARMOR_TOUGHNESS, TOUGH_UUID, done);
            apply(p, EntityAttributes.GENERIC_MOVEMENT_SPEED, SPEED_UUID, done);
            apply(p, EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, KB_UUID, done);
        }
    }

    private static void apply(ServerPlayerEntity p, EntityAttribute attr, UUID uuid, boolean on) {
        EntityAttributeInstance inst = p.getAttributeInstance(attr);
        if (inst == null) {
            return;
        }
        EntityAttributeModifier old = inst.getModifier(uuid);
        if (on) {
            if (old == null || Math.abs(old.getValue() - BONUS) > 1e-6) {
                if (old != null) inst.removeModifier(uuid);
                inst.addPersistentModifier(new EntityAttributeModifier(uuid, NAME, BONUS,
                        EntityAttributeModifier.Operation.MULTIPLY_TOTAL));
            }
        } else if (old != null) {
            inst.removeModifier(uuid);
        }
    }
}