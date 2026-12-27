package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.StringNbtReader;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.registry.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * V1.3.0 商城：金魂币购买材料 / 魂导器。
 * 客户端 ShopScreen 选商品与数量后发送 SHOP_BUY_CHANNEL，服务端在此校验余额并扣款发货。
 */
public final class ShopManager {
    private ShopManager() {}

    public static void openShop(MinecraftServer server, ServerPlayerEntity player, String shopId) {
        if (player == null) return;
        if (DialogBridge.inCombatZone(player)) {
            player.sendMessage(Text.literal("§e战斗或试炼进行中，无法打开商店。"), true);
            return;
        }
        String shop = ShopData.isValidShop(shopId) ? shopId : ShopData.SHOP_MATS;
        if (!DouluoUiMod.hasUiClient(player)) {
            player.sendMessage(Text.literal("§e当前客户端未安装斗罗 UI 模组，无法打开图形商城；请使用整合包自带客户端。"), true);
            return;
        }
        // V1.3.5：商城继承对话无敌并标记模态，关闭后可由客户端返回原对话节点
        try {
            DialogBridge.noteModalOpen(player);
        } catch (Throwable ignored) {
        }
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeString(shop, 32);
        ServerPlayNetworking.send(player, DouluoUiMod.SHOP_OPEN_CHANNEL, buf);
    }

    public static boolean handleBuy(MinecraftServer server, ServerPlayerEntity player, int goodsId, int qty) {
        if (player == null) return false;
        if (DialogBridge.inCombatZone(player)) {
            player.sendMessage(Text.literal("§e战斗或试炼进行中，无法购买物品。"), true);
            return false;
        }
        ShopData.Goods g = ShopData.find(goodsId);
        if (g == null) {
            player.sendMessage(Text.literal("§c商品不存在（编号 " + goodsId + "）。"), true);
            return false;
        }
        if (qty < 1) qty = 1;
        if (qty > ShopData.MAX_QTY) qty = ShopData.MAX_QTY;
        long costLong = (long) g.price() * qty;
        if (costLong > Integer.MAX_VALUE) {
            player.sendMessage(Text.literal("§c购买数量过大，金额超出上限。"), true);
            return false;
        }
        int cost = (int) costLong;
        List<ItemStack> rewards = buildGoods(g, qty);
        if (rewards.isEmpty()) {
            player.sendMessage(Text.literal("§c商品数据异常，本次购买未扣款，请联系管理员。"), true);
            return false;
        }
        int gold = CurrencyManager.getGold(player);
        if (gold < cost) {
            player.sendMessage(Text.literal("§c金魂币不足：购买 " + g.name() + " ×" + qty + " 需要 §e" + cost
                    + " §c金魂币，当前金币栏仅有 §e" + gold + " §c金魂币。"), false);
            return false;
        }
        if (!CurrencyManager.spend(server, player, cost)) {
            player.sendMessage(Text.literal("§c扣款失败，请重试。"), true);
            return false;
        }
        for (ItemStack st : rewards) {
            if (st != null && !st.isEmpty()) SoulBoneManager.giveOrDrop(player, st);
        }
        int left = CurrencyManager.getGold(player);
        int totalQty = Math.max(1, g.count()) * qty;
        String qtyText = g.count() > 1 ? (" ×" + qty + "份（共 " + totalQty + " 件）") : (" ×" + qty);
        player.sendMessage(Text.literal("§a购买成功：§f" + g.name() + "§a" + qtyText + "，花费 §e" + cost
                + " §a金魂币，金币栏余额 §e" + left + " §a金魂币。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.ENTITY_EXPERIENCE_ORB_PICKUP, SoundCategory.PLAYERS, 0.75f, 1.15f);
        return true;
    }

    /** 先完整生成待发物品，确认商品数据有效后再扣款，避免解析失败时白扣金魂币。 */
    private static List<ItemStack> buildGoods(ShopData.Goods g, int qty) {
        long totalLong = (long) Math.max(1, g.count()) * qty;
        if (totalLong <= 0 || totalLong > 1_000_000L) return Collections.emptyList();
        int total = (int) totalLong;
        List<ItemStack> out = new ArrayList<>();
        if ("nbt".equals(g.kind())) {
            ItemStack proto;
            try {
                proto = ItemStack.fromNbt(StringNbtReader.parse(g.key()));
            } catch (Throwable t) {
                return Collections.emptyList();
            }
            if (proto == null || proto.isEmpty()) return Collections.emptyList();
            int max = Math.max(1, proto.getMaxCount());
            while (total > 0) {
                int n = Math.min(max, total);
                ItemStack st = proto.copy();
                st.setCount(n);
                out.add(st);
                total -= n;
            }
        } else if ("cmd".equals(g.kind())) {
            int cmd;
            try {
                cmd = Integer.parseInt(g.key());
            } catch (Throwable t) {
                return Collections.emptyList();
            }
            while (total > 0) {
                int n = Math.min(64, total);
                out.add(CustomItems.makeStack(cmd, n));
                total -= n;
            }
        } else {
            Identifier id = Identifier.tryParse(g.key());
            if (id == null) return Collections.emptyList();
            Item item = Registries.ITEM.get(id);
            if (item == null || item == net.minecraft.item.Items.AIR) return Collections.emptyList();
            int max = Math.max(1, new ItemStack(item, 1).getMaxCount());
            while (total > 0) {
                int n = Math.min(max, total);
                out.add(new ItemStack(item, n));
                total -= n;
            }
        }
        return out;
    }
}