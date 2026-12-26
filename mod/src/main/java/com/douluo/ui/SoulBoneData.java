package com.douluo.ui;

import java.util.ArrayList;
import java.util.List;

/**
 * v1.3.0 魂骨体系共享数据（服务端逻辑与客户端魂骨 UI 共用，不依赖 Minecraft 类）。
 * 六部位 × 四档年份品质 + 九种属性倾向，每块魂骨提供固定面板加成与一条魂骨技。
 */
public final class SoulBoneData {
    public static final int COOLDOWN_TICKS = 8 * 20;
    private SoulBoneData() {}

    public static final int PART_COUNT = 6;
    public static final int QUALITY_TIERS = 5; // q 1..5：百年/千年/万年/十万年/百万年（v1.3.2）
    public static final int ATTR_COUNT = 9;

    public static final int CMD_LEGACY_BONE = 2222;
    public static final int CMD_BONE_SHARD = 2218;
    public static final int CMD_BONE_BASE = 2400;         // 2400..2423：百年~十万年 part*4 + (q-1)
    public static final int CMD_BONE_MILLION_BASE = 2424; // 2424..2429：百万年六部位（保持旧号不变）
    public static final int CMD_BOX_BASE = 2430;           // 2430..2434：百年/千年/万年/十万年/百万年魂骨匣
    public static final int CMD_BOX_RANDOM = 2435;         // 未定品阶魂骨匣：5 碎片右键融合，开启时按概率掷品质

    public static final String[] PART_KEYS = {"head", "torso", "larm", "rarm", "lleg", "rleg"};
    public static final String[] PART_NAMES = {"头骨", "躯干骨", "左臂骨", "右臂骨", "左腿骨", "右腿骨"};
    public static final String[] PART_DESCS = {
            "灵台清明，主精神与生命",
            "脊骨如岳，主生命、护甲与韧性",
            "左臂强攻，主攻击与出手速度",
            "右臂掌控，主重击与抗击退",
            "左腿疾行，主身法与移速",
            "右腿稳足，主护甲韧性与平衡"
    };
    public static final String[] QUALITY_NAMES = {"百年", "千年", "万年", "十万年", "百万年"};
    public static final String[] QUALITY_COLOR_CODES = {"§a", "§b", "§d", "§6", "§c"};
    /** ARGB 颜色，给客户端 UI 使用。 */
    public static final int[] QUALITY_COLORS = {
            0xFF7ED6A5, 0xFF6FB8FF, 0xFFC58CFF, 0xFFFFD86B, 0xFFFF5F5F
    };
    /** v1.3.2：5 枚碎片融合魂骨匣的随机品质概率（百分比，索引 0..4 = 百年..百万年），合计 100。 */
    public static final int[] RANDOM_BOX_WEIGHTS = {40, 30, 15, 10, 5};
    /** 与数据包魂环属性 dl_ringsp 顺序一致：0毒 1力量 2冰 3雷霆 4火 5暗影 6生命 7疾风 8精神。 */
    public static final String[] ATTR_NAMES = {"毒", "力量", "冰", "雷霆", "火", "暗影", "生命", "疾风", "精神"};
    public static final String[] ATTR_DESCS = {
            "毒体淬炼：最大生命小幅提升",
            "强攻之势：攻击伤害提升",
            "玄冰护体：护甲提升",
            "雷霆疾走：攻击速度提升",
            "炽火灼魂：攻击伤害提升",
            "暗影潜行：移动速度提升",
            "生命本源：最大生命显著提升",
            "疾风步法：移动速度提升",
            "精神凝练：气运与生命小幅提升"
    };
    public static final String[] SKILL_NAMES = {"精神冲击", "骨甲护盾", "裂空爪", "崩山拳", "疾影步", "踏空"};
    public static final String[] SKILL_DESCS = {
            "释放精神力震击周围 8 格敌人，造成伤害并使其发光、迟缓。",
            "凝聚骨甲护盾，获得伤害吸收与抗性提升。",
            "向前方 100°、8 格内至多 5 个目标撕出裂空爪痕，造成高额伤害与击退。",
            "重拳轰击前方地面，震伤周围 5.5 格内至多 6 个敌人并击退、迟缓。",
            "借魂骨之力向前方疾掠一段距离，并获得短暂速度提升。",
            "踏空而起，获得升空与缓降，冲击周围 5.5 格内至多 6 个敌人并使其迟缓。"
    };

    public static boolean isBoneCmd(int cmd) {
        return (cmd >= CMD_BONE_BASE && cmd < CMD_BONE_BASE + PART_COUNT * 4)
                || (cmd >= CMD_BONE_MILLION_BASE && cmd < CMD_BONE_MILLION_BASE + PART_COUNT);
    }

    public static int boneCmd(int part, int quality) {
        if (quality >= 5) return CMD_BONE_MILLION_BASE + part;
        return CMD_BONE_BASE + part * 4 + (quality - 1);
    }

    public static int partFromCmd(int cmd) {
        if (cmd >= CMD_BONE_MILLION_BASE && cmd < CMD_BONE_MILLION_BASE + PART_COUNT) {
            return cmd - CMD_BONE_MILLION_BASE;
        }
        return (cmd - CMD_BONE_BASE) / 4;
    }

    /** 返回 1..5 档品质。 */
    public static int qualityFromCmd(int cmd) {
        if (cmd >= CMD_BONE_MILLION_BASE && cmd < CMD_BONE_MILLION_BASE + PART_COUNT) return 5;
        return (cmd - CMD_BONE_BASE) % 4 + 1;
    }

    public static boolean isBoxCmd(int cmd) {
        return cmd >= CMD_BOX_BASE && cmd <= CMD_BOX_BASE + QUALITY_TIERS - 1;
    }

    public static int boxQuality(int cmd) {
        return cmd - CMD_BOX_BASE + 1;
    }

    public static String attrName(int attr) {
        return attr >= 0 && attr < ATTR_COUNT ? ATTR_NAMES[attr] : "未知";
    }

    public static String boneName(int part, int quality, int attr) {
        return QUALITY_NAMES[clampQ(quality) - 1] + "·" + PART_NAMES[clampPart(part)] + "·" + attrName(attr);
    }

    public static int clampQ(int q) {
        return Math.max(1, Math.min(QUALITY_TIERS, q));
    }

    public static int clampPart(int p) {
        return Math.max(0, Math.min(PART_COUNT - 1, p));
    }

    /**
     * 计算一块魂骨的属性加成，返回 8 项：
     * [0]最大生命 [1]护甲 [2]护甲韧性 [3]攻击伤害 [4]移动速度(绝对加成, 原版基础 0.1)
     * [5]攻击速度 [6]击退抗性 [7]气运
     */
    public static double[] bonus(int part, int quality, int attr) {
        // v1.3.2：百万年（q=5）= 百年基础 ×6（比十万年 ×4 高 50%）
        double q = clampQ(quality) >= 5 ? 6.0 : clampQ(quality);
        double[] b = new double[8];
        switch (clampPart(part)) {
            case 0 -> { // 头骨
                b[0] += 0.8 * q;
                b[7] += 0.75 * q;
                b[5] += 0.01 * q;
            }
            case 1 -> { // 躯干骨
                b[0] += 2.2 * q;
                b[1] += 1.0 * q;
                b[2] += 0.5 * q;
            }
            case 2 -> { // 左臂骨
                b[3] += 1.0 * q;
                b[5] += 0.06 * q;
            }
            case 3 -> { // 右臂骨
                b[3] += 1.4 * q;
                b[6] += 0.05 * q;
            }
            case 4 -> { // 左腿骨
                b[4] += 0.0032 * q;
                b[5] += 0.02 * q;
            }
            default -> { // 右腿骨
                b[4] += 0.0018 * q;
                b[2] += 0.8 * q;
                b[1] += 0.5 * q;
            }
        }
        switch (Math.floorMod(attr, ATTR_COUNT)) {
            case 0 -> b[0] += 0.4 * q; // 毒
            case 1 -> b[3] += 0.45 * q; // 力量
            case 2 -> b[1] += 0.4 * q; // 冰
            case 3 -> b[5] += 0.03 * q; // 雷霆
            case 4 -> b[3] += 0.35 * q; // 火
            case 5 -> b[4] += 0.0012 * q; // 暗影
            case 6 -> b[0] += 0.8 * q; // 生命
            case 7 -> b[4] += 0.0015 * q; // 疾风
            default -> { // 精神
                b[7] += 0.4 * q;
                b[0] += 0.25 * q;
            }
        }
        // v1.3.0 战力平衡：魂骨属性整体下调（生命 ×0.5，护甲/韧性/攻击/击退抗性 ×0.7，移速 ×0.75，攻速 ×0.8，气运不变）
        b[0] *= 0.5;
        b[1] *= 0.7;
        b[2] *= 0.7;
        b[3] *= 0.7;
        b[4] *= 0.75;
        b[5] *= 0.8;
        b[6] *= 0.7;
        return b;
    }

    public static List<String> describeBonus(int part, int quality, int attr) {
        double[] b = bonus(part, quality, attr);
        List<String> out = new ArrayList<>();
        if (b[0] > 0.001) out.add(String.format("最大生命 +%.1f", b[0]));
        if (b[1] > 0.001) out.add(String.format("护甲 +%.1f", b[1]));
        if (b[2] > 0.001) out.add(String.format("护甲韧性 +%.1f", b[2]));
        if (b[3] > 0.001) out.add(String.format("攻击伤害 +%.2f", b[3]));
        if (b[4] > 0.00001) out.add(String.format("移动速度 +%.1f%%", b[4] / 0.1 * 100.0));
        if (b[5] > 0.001) out.add(String.format("攻击速度 +%.2f", b[5]));
        if (b[6] > 0.001) out.add(String.format("击退抗性 +%.0f%%", b[6] * 100.0));
        if (b[7] > 0.001) out.add(String.format("气运 +%.2f", b[7]));
        return out;
    }

    private static final int[] BONE_WIND={5,0,4,6,0,3};
    public static int boneWind(int part) {return BONE_WIND[clampPart(part)];}
    public static String skillName(int part) {
        return SKILL_NAMES[clampPart(part)];
    }

    public static String skillDesc(int part) {
        return SKILL_DESCS[clampPart(part)];
    }
}