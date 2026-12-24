package com.douluo.ui;

import net.minecraft.util.Formatting;

/**
 * V1.3.0 魂导器（空间存储型）定义：5 档，最低 +20 格 / 1000 金魂币，最高 +100 格 / 5000 金魂币。
 * CMD 2450~2454 对应 1~5 档；道具本体是带 CustomModelData 的雪球（由资源包映射各自模型）。
 */
public final class SoulToolData {
    private SoulToolData() {}

    public static final int CMD_BASE = 2450;
    public static final int TIERS = 5;

    public static final String[] NAMES = {
            "明月囊", "乾坤袋", "百宝锦囊", "瀚海乾坤囊", "二十四桥明月夜"
    };
    public static final String[] DESCS = {
            "基础的魂导存储器物，内藏二十格空间",
            "以魂力折叠空间的魂导袋，内藏四十格空间",
            "织入魂导法阵的锦囊，内藏六十格空间",
            "瀚海名匠所制的乾坤囊，内藏八十格空间",
            "魂导器宗师之作，二十四桥映月，内藏百格空间"
    };
    public static final int[] CAPACITY = {20, 40, 60, 80, 100};
    public static final int[] PRICE = {1000, 1800, 2800, 3800, 5000};
    public static final Formatting[] COLORS = {
            Formatting.WHITE, Formatting.GREEN, Formatting.AQUA, Formatting.BLUE, Formatting.GOLD
    };

    public static boolean isTier(int tier) {
        return tier >= 1 && tier <= TIERS;
    }

    public static int cmdOfTier(int tier) {
        return CMD_BASE + Math.max(1, Math.min(TIERS, tier)) - 1;
    }

    /** 返回 1~5 档；不是魂导器返回 0。 */
    public static int tierOfCmd(int cmd) {
        int t = cmd - CMD_BASE + 1;
        return isTier(t) ? t : 0;
    }

    public static String nameOfTier(int tier) {
        return isTier(tier) ? NAMES[tier - 1] : "无";
    }

    public static int capacityOfTier(int tier) {
        return isTier(tier) ? CAPACITY[tier - 1] : 0;
    }

    public static int priceOfTier(int tier) {
        return isTier(tier) ? PRICE[tier - 1] : 0;
    }

    public static String descOfTier(int tier) {
        return isTier(tier) ? DESCS[tier - 1] : "";
    }
}