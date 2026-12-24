package com.douluo.ui;

import net.minecraft.item.ItemStack;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;

/**
 * V1.3.0 金魂币钱包（金币栏）：
 * 货币不再以物品形式占背包格子，而是记在计分板 dl_gold 上（金币栏余额）。
 * 旧存档里遗留的金魂币物品（雪球 CMD 2201）会由 tick 自动扫描并折算进金币栏。
 */
public final class CurrencyManager {
    private CurrencyManager() {}

    public static final String SCORE_GOLD = "dl_gold";

    public static int getGold(ServerPlayerEntity player) {
        return Math.max(0, SoulBoneManager.readScore(player, SCORE_GOLD));
    }

    public static void addGold(MinecraftServer server, ServerPlayerEntity player, int amount) {
        if (amount <= 0) return;
        long next = (long) getGold(player) + amount;
        SoulBoneManager.setScore(server, player, SCORE_GOLD, (int) Math.min(Integer.MAX_VALUE, next));
    }

    public static boolean spend(MinecraftServer server, ServerPlayerEntity player, int amount) {
        if (amount < 0) return false;
        if (amount == 0) return true;
        int cur = getGold(player);
        if (cur < amount) return false;
        SoulBoneManager.setScore(server, player, SCORE_GOLD, cur - amount);
        return true;
    }

    /** 每 10 tick 扫一次在线玩家背包，把遗留的金魂币物品自动入账到金币栏。 */
    public static void tick(MinecraftServer server) {
        if (server.getTicks() % 10 != 0) return;
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            try {
                migrateLegacy(p);
            } catch (Throwable ignored) {
            }
        }
    }

    public static void migrateLegacy(ServerPlayerEntity player) {
        MinecraftServer server = player.getServer();
        if (server == null) return;
        var inv = player.getInventory();
        int total = 0;
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (st == null || st.isEmpty()) continue;
            if (CustomItems.cmdOf(st) == CustomItems.CMD_GOLD) {
                total += st.getCount();
                inv.removeStack(i);
            }
        }
        if (total > 0) {
            addGold(server, player, total);
            player.sendMessage(Text.literal("§6背包中的 " + total + " 枚金魂币已自动存入金币栏。"), true);
        }
    }
}