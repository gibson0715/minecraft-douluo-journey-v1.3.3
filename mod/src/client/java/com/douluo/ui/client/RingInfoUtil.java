package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;

import java.util.Locale;

/**
 * v27 客户端魂环信息工具：把服务端同步来的 dl_ringyr1..9 / dl_ringsp1..9 翻译成「年份 / 档位 / 来源魂兽 / 属性」，
 * 供魂师面板（CultivatorScreen）等 UI 展示。与 RingMeta（服务端）保持同一套物种表顺序。
 */
public final class RingInfoUtil {
    public static final String[] TIER_NAMES = {"", "十年", "百年", "千年", "万年", "十万年"};
    private static final int[] TIER_COLORS = {
            0xFF9CA3AF, 0xFFF2F5F8, 0xFFFFE066, 0xFFD9A6FF, 0xFF9A5CE6, 0xFFFF5A5A
    };
    /** 下标 1..16 = 16 种魂兽（与 SoulBeastManager.SPECIES 同序），17..29 = 13 位 Boss。 */
    public static final String[] SP_CN = {
            "未知魂兽",
            "曼陀罗蛇", "人面魔蛛", "幽冥狼", "凤尾鸡冠蛇",
            "大地暴熊", "冰晶雪狐", "紫晶翼狮", "疾风魔狼",
            "冰原冰蝎", "紫雷鹰", "暗金恐爪熊", "地穴蛛皇",
            "极北雪猿", "噬魂妖花", "黄金鳄王", "玄冰蛇皇",
            "泰坦巨猿", "天青牛蟒", "冰碧帝皇蝎", "深海魔鲸", "胡列娜",
            "邪月", "焱", "骨斗罗·古榕", "昊天斗罗·唐昊", "海神斗罗·波塞西", "修罗斗罗·唐晨", "海神·唐三", "教皇·比比东"
    };
    private static final int[] SP_ATTR = {
            0,
            1, 1, 6, 8,
            2, 3, 4, 8,
            3, 4, 2, 6,
            3, 9, 2, 3,
            2, 7, 3, 2, 9,
            8, 5, 2, 2, 7, 6, 9, 1
    };
    public static final String[] ATTR_CN = {"无", "毒", "力量", "冰", "雷霆", "火", "暗影", "生命", "疾风", "精神"};

    private RingInfoUtil() {
    }

    /** 年份 → 档位 1..5（十年/百年/千年/万年/十万年）。 */
    public static int tierOfYear(int y) {
        if (y <= 0) return 0;
        if (y < 100) return 1;
        if (y < 1000) return 2;
        if (y < 10000) return 3;
        if (y < 100000) return 4;
        return 5;
    }

    public static int defaultYearForTier(int tier) {
        return switch (Math.max(1, Math.min(5, tier))) {
            case 1 -> 50;
            case 2 -> 500;
            case 3 -> 5000;
            case 4 -> 50000;
            default -> 100000;
        };
    }

    public static int tierColor(int tier) {
        return TIER_COLORS[Math.max(1, Math.min(5, tier))];
    }

    public static String speciesName(int sp) {
        return (sp > 0 && sp < SP_CN.length) ? SP_CN[sp] : "未知魂兽";
    }

    public static int attrOfSp(int sp) {
        return (sp > 0 && sp < SP_ATTR.length) ? SP_ATTR[sp] : 0;
    }

    public static String attrName(int attr) {
        return (attr >= 0 && attr < ATTR_CN.length) ? ATTR_CN[attr] : "无";
    }

    /** 第 slot(1..9) 魂环年份（老存档无年份时按档位中点兜底；未吸收返回 0）。 */
    public static int ringYear(MinecraftClient c, int slot) {
        int rings = ScoreUtil.get(c, "dl_rings");
        if (slot < 1 || slot > rings) return 0;
        int y = ScoreUtil.get(c, "dl_ringyr" + slot);
        if (y > 0) return y;
        int tier = ScoreUtil.get(c, "dl_ring" + slot);
        return tier <= 0 ? 0 : defaultYearForTier(tier);
    }

    public static String fmtYear(int y) {
        return String.format(Locale.ROOT, "%,d", y);
    }

    /** v1.3.3：与服务端 RingMeta.ringStrength 同一套强度公式（用于 C 面板主属性显示）。 */
    public static double ringStrength(int y) {
        if (y <= 0) return 0.0;
        if (y < 100) return 0.02 + 0.02 * (y / 100.0);
        if (y < 1000) return 0.04 + 0.04 * ((y - 100) / 900.0);
        if (y < 10000) return 0.08 + 0.08 * ((y - 1000) / 9000.0);
        if (y < 100000) return 0.16 + 0.14 * ((y - 10000) / 90000.0);
        return 0.30 + 0.05 * Math.min(1.0, Math.log10(y / 100000.0));
    }

    /** v1.3.3：C 面板可见的主属性被动（累计最强属性 + 强度；其余属性保留 30% 收益）。 */
    public static String primarySummary(MinecraftClient c) {
        int rings = Math.max(0, Math.min(9, ScoreUtil.get(c, "dl_rings")));
        double[] acc = new double[ATTR_CN.length];
        for (int i = 1; i <= rings; i++) {
            int sp = ScoreUtil.get(c, "dl_ringsp" + i);
            int attr = attrOfSp(sp);
            int y = ringYear(c, i);
            if (attr > 0 && y > 0) acc[attr] += ringStrength(y);
        }
        int best = 0;
        for (int a = 1; a < acc.length; a++) {
            if (acc[a] > acc[best]) best = a;
        }
        if (best == 0 || acc[best] <= 0.0) return "主属性：未激活";
        return "主属性：" + ATTR_CN[best] + "（强度 " + String.format(Locale.ROOT, "%.2f", acc[best]) + "，其余属性保留30%）";
    }
}