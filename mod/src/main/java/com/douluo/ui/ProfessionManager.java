package com.douluo.ui;

import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

/**
 * v1.3.0 生活职业：锻造与炼药。
 * 经验/等级保存在计分板 dl_forge_lv / dl_forge_exp / dl_alch_lv / dl_alch_exp。
 * 同一角色可以双修；等级上限 10，升级所需经验 = 20 + (当前等级-1)*15。
 */
public final class ProfessionManager {
    private ProfessionManager() {}

    public static final String SCORE_FORGE_LV = "dl_forge_lv";
    public static final String SCORE_FORGE_EXP = "dl_forge_exp";
    public static final String SCORE_ALCH_LV = "dl_alch_lv";
    public static final String SCORE_ALCH_EXP = "dl_alch_exp";
    public static final int MAX_LEVEL = 10;

    public static int expNeed(int level) {
        return 20 + Math.max(0, level - 1) * 15;
    }

    public static void touch(ServerPlayerEntity player) {
        MinecraftServer server = player.getServer();
        if (server == null) return;
        if (SoulBoneManager.readScore(player, SCORE_FORGE_LV) <= 0) {
            SoulBoneManager.setScore(server, player, SCORE_FORGE_LV, 1);
        }
        if (SoulBoneManager.readScore(player, SCORE_ALCH_LV) <= 0) {
            SoulBoneManager.setScore(server, player, SCORE_ALCH_LV, 1);
        }
    }

    public static void tick(MinecraftServer server) {
        if (server.getTicks() % 20 != 0) return;
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            try {
                touch(p);
            } catch (Throwable ignored) {
            }
        }
    }

    public static String lvScore(String prof) {
        return WorkshopData.FORGE.equals(prof) ? SCORE_FORGE_LV : SCORE_ALCH_LV;
    }

    public static String expScore(String prof) {
        return WorkshopData.FORGE.equals(prof) ? SCORE_FORGE_EXP : SCORE_ALCH_EXP;
    }

    /** 客户端查询等级（读同步快照由客户端自行处理；此处服务端用）。 */
    public static boolean craft(MinecraftServer server, ServerPlayerEntity player, int recipeId) {
        WorkshopData.Recipe r = WorkshopData.find(recipeId);
        if (r == null) {
            return false;
        }
        if (DialogBridge.inCombatZone(player)) {
            player.sendMessage(Text.literal("§e战斗或试炼进行中，无法进行工坊制作。"), true);
            return false;
        }
        touch(player);
        int lv = Math.max(1, SoulBoneManager.readScore(player, lvScore(r.profession())));
        if (lv < r.reqLevel()) {
            player.sendMessage(Text.literal("§c" + WorkshopData.professionName(r.profession()) + "等级不足：需要 Lv."
                    + r.reqLevel() + "（当前 Lv." + lv + "）。"), true);
            return false;
        }
        for (WorkshopData.Ingredient ing : r.inputs()) {
            int have = count(player, ing);
            if (have < ing.count()) {
                player.sendMessage(Text.literal("§c材料不足：" + WorkshopData.ingredientName(ing)
                        + " 需要 " + ing.count() + "，当前 " + have + "。"), true);
                return false;
            }
        }
        for (WorkshopData.Ingredient ing : r.inputs()) {
            if (isGold(ing)) {
                CurrencyManager.spend(server, player, ing.count());
            } else {
                remove(player, ing, ing.count());
            }
        }
        ItemStack out;
        if ("cmd".equals(r.outputKind())) {
            out = CustomItems.makeStack(Integer.parseInt(r.outputKey()), r.outputCount());
        } else {
            Identifier id = new Identifier(r.outputKey());
            Item item = Registries.ITEM.get(id);
            out = new ItemStack(item, r.outputCount());
        }
        SoulBoneManager.giveOrDrop(player, out);

        int exp = Math.max(0, SoulBoneManager.readScore(player, expScore(r.profession()))) + r.exp();
        String lvObj = lvScore(r.profession());
        String expObj = expScore(r.profession());
        int oldLv = lv;
        boolean leveled = false;
        while (lv < MAX_LEVEL && exp >= expNeed(lv)) {
            exp -= expNeed(lv);
            lv++;
            leveled = true;
        }
        if (lv >= MAX_LEVEL) {
            exp = Math.min(exp, expNeed(MAX_LEVEL));
        }
        SoulBoneManager.setScore(server, player, lvObj, lv);
        SoulBoneManager.setScore(server, player, expObj, exp);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                leveled ? SoundEvents.ENTITY_PLAYER_LEVELUP : SoundEvents.BLOCK_ANVIL_USE,
                SoundCategory.PLAYERS, leveled ? 0.7f : 0.55f, leveled ? 1.1f : 1.35f);
        if (leveled) {
            player.sendMessage(Text.literal("§6[唐门工坊] " + WorkshopData.professionName(r.profession()) + "升级！Lv."
                    + oldLv + " → §eLv." + lv + "§6（" + r.name() + " 制作成功）"), false);
        } else {
            player.sendMessage(Text.literal("§a制作成功：" + r.name() + " §7(" + WorkshopData.professionName(r.profession())
                    + " Lv." + lv + " · 经验 " + exp + "/" + expNeed(lv) + ")"), true);
        }
        return true;
    }

    private static boolean isGold(WorkshopData.Ingredient ing) {
        return ing.isCmd() && ing.cmd() == CustomItems.CMD_GOLD;
    }

    private static int count(ServerPlayerEntity player, WorkshopData.Ingredient ing) {
        if (isGold(ing)) {
            return CurrencyManager.getGold(player);
        }
        int n = 0;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (matches(st, ing)) {
                n += st.getCount();
            }
        }
        return n;
    }

    private static void remove(ServerPlayerEntity player, WorkshopData.Ingredient ing, int count) {
        int left = count;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size() && left > 0; i++) {
            ItemStack st = inv.getStack(i);
            if (!matches(st, ing)) continue;
            int take = Math.min(left, st.getCount());
            st.decrement(take);
            left -= take;
        }
    }

    private static boolean matches(ItemStack st, WorkshopData.Ingredient ing) {
        if (st == null || st.isEmpty()) return false;
        if (ing.isCmd()) {
            return CustomItems.cmdOf(st) == ing.cmd();
        }
        Identifier id = new Identifier(ing.key());
        return Registries.ITEM.getId(st.getItem()).equals(id);
    }
}