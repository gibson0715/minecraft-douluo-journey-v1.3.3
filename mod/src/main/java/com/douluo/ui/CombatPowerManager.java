package com.douluo.ui;

import net.minecraft.entity.attribute.EntityAttribute;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;

/**
 * v1.3.2 战力系统（方案 A：分项加总式）。
 * 总战力 = 等级分 + 属性分 + 魂环分 + 魂骨分 + 武魂分 + 特殊分。
 * 只把总战力写入计分板 dl_combat_power 供魂师面板（C 界面）显示，不展示分项、不做多人倍率。
 * 每秒（20 tick）为在线玩家重算一次。
 *
 * v1.3.3 公式校准（①+② 的 ②）：
 *   魂骨属性会写进玩家面板属性；旧公式的属性分又按面板属性折算一遍、魂骨分再计一次，导致
 *   魂骨被双重计分（百万年躯干骨最明显）。现改为：属性分先扣除魂骨贡献的 8 项属性，
 *   只计等级成长 / 仙草 / 唐门被动等非魂骨属性；魂骨统一只通过“魂骨分”计一次。
 */
public final class CombatPowerManager {
    private CombatPowerManager() {}

    public static final String SCORE_POWER = "dl_combat_power";

    /** 魂骨分：百年/千年/万年/十万年/百万年（百万年 1800 分/块）。 */
    private static final int[] BONE_SCORES = {60, 150, 400, 900, 1800};
    /** 魂环分：十年/百年/千年/万年/十万年/百万年。 */
    private static final int[] RING_TIER_SCORES = {10, 30, 100, 300, 600, 1200};

    public static void tick(MinecraftServer server) {
        if (server.getTicks() % 20 != 0) {
            return;
        }
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            try {
                SoulBoneManager.setScore(server, p, SCORE_POWER, compute(p));
            } catch (Throwable ignored) {
            }
        }
    }

    public static int ringYearScore(int year) {
        if (year >= 1_000_000) return RING_TIER_SCORES[5];
        if (year >= 100_000) return RING_TIER_SCORES[4];
        if (year >= 10_000) return RING_TIER_SCORES[3];
        if (year >= 1_000) return RING_TIER_SCORES[2];
        if (year >= 100) return RING_TIER_SCORES[1];
        return RING_TIER_SCORES[0];
    }

    private static double attr(ServerPlayerEntity p, EntityAttribute a) {
        try {
            return p.getAttributeValue(a);
        } catch (Throwable ignored) {
            return 0.0;
        }
    }

    public static int compute(ServerPlayerEntity p) {
        int level = Math.max(0, SoulBoneManager.readScore(p, "dl_power"));
        int awakened = SoulBoneManager.readScore(p, "dl_awakened");
        int rings = Math.max(0, Math.min(9, SoulBoneManager.readScore(p, "dl_rings")));

        // ① 等级分
        int levelScore = level * 10;

        // ② 属性分（按当前实际面板属性折算：含成长、仙草、唐门被动等全部持久加成）
        double hp = Math.max(0.0, attr(p, EntityAttributes.GENERIC_MAX_HEALTH));
        double armor = Math.max(0.0, attr(p, EntityAttributes.GENERIC_ARMOR));
        double tough = Math.max(0.0, attr(p, EntityAttributes.GENERIC_ARMOR_TOUGHNESS));
        double atk = Math.max(0.0, attr(p, EntityAttributes.GENERIC_ATTACK_DAMAGE));
        double speed = Math.max(0.0, attr(p, EntityAttributes.GENERIC_MOVEMENT_SPEED) - 0.1);
        double atkSpeed = Math.max(0.0, attr(p, EntityAttributes.GENERIC_ATTACK_SPEED) - 4.0);
        double kb = Math.max(0.0, attr(p, EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE));

        // v1.3.3 ②：扣除魂骨已注入面板的 8 项属性，避免“属性分 + 魂骨分”双重计分
        double[] boneSum = new double[8];
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            int q = Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, SoulBoneManager.qualityOf(p, i)));
            if (q > 0) {
                double[] b = SoulBoneData.bonus(i, q, SoulBoneManager.attrOf(p, i));
                for (int k = 0; k < 8; k++) {
                    boneSum[k] += b[k];
                }
            }
        }
        hp = Math.max(0.0, hp - boneSum[0]);
        armor = Math.max(0.0, armor - boneSum[1]);
        tough = Math.max(0.0, tough - boneSum[2]);
        atk = Math.max(0.0, atk - boneSum[3]);
        speed = Math.max(0.0, speed - boneSum[4]);
        atkSpeed = Math.max(0.0, atkSpeed - boneSum[5]);
        kb = Math.max(0.0, kb - boneSum[6]);

        int attrScore = (int) Math.round(hp * 8.0 + armor * 16.0 + tough * 10.0 + atk * 50.0
                + speed * 4000.0 + atkSpeed * 25.0 + kb * 100.0);

        // ③ 魂环分
        int ringScore = 0;
        for (int i = 1; i <= rings; i++) {
            ringScore += ringYearScore(SoulBoneManager.readScore(p, "dl_ringyr" + i));
        }

        // ④ 魂骨分
        int boneScore = 0;
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            int q = Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, SoulBoneManager.readScore(p, "dl_sb_q" + i)));
            if (q > 0) {
                boneScore += BONE_SCORES[q - 1];
            }
        }

        // ⑤ 武魂分（觉醒 50 + 已解锁魂技数 ×10 + 第 7 魂环解锁武魂真身 +100）
        int wuhunScore = 0;
        if (awakened == 1) {
            wuhunScore = 50 + rings * 10 + (CombatEvents.seventhRing(p) ? 100 : 0);
        }

        // ⑥ 特殊分（神位、神赐魂环/神技、玄天功、仙草、唐门绝学、杀神领域、百胜）
        int special = 0;
        if (SoulBoneManager.readScore(p, "dl_god") >= 1) special += 800;
        if (SoulBoneManager.readScore(p, "dl_god_ring") >= 1) special += 200;
        if (SoulBoneManager.readScore(p, "dl_god_skill") >= 1) special += 200;
        if (SoulBoneManager.readScore(p, "dl_xtg") == 1) special += 150;
        special += Integer.bitCount((int) (SoulBoneManager.herbBonusMask(p) & 0x1FL)) * 60;
        special += Integer.bitCount((int) (SoulBoneManager.tangmenPassiveMask(p) & 0x7L)) * 70;
        var tags = p.getCommandTags();
        if (tags.contains("dl_killing_domain")) special += 250;
        if (tags.contains("dl_killing_domain_awakened")) special += 250;
        if (tags.contains("dl_hundred")) special += 300;

        int total = levelScore + attrScore + ringScore + boneScore + wuhunScore + special;
        return Math.max(0, total);
    }
}