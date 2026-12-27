package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtList;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.WorldSavePath;

import java.io.File;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;

/**
 * V1.3.0 魂导器管理（服务端）：
 * - 每个玩家 E 背包界面只有一个魂导器槽位，计分板 dl_tool 记录已安装档位（0=空，1~5）。
 * - 魂导器自带独立空间存储（按玩家 UUID 持久化到世界存档 douluo_soultool.dat）。
 * - 客户端通过 SoulToolScreen 存取物品，所有操作由服务端校验后同步。
 */
public final class SoulToolManager {
    private SoulToolManager() {}

    public static final String SCORE_TOOL = "dl_tool";
    public static final int SLOT_INSTALL = 0;
    public static final int SLOT_OPEN = 1;
    public static final int SLOT_UNINSTALL = 2;
    public static final int ACTION_DEPOSIT = 0;
    public static final int ACTION_WITHDRAW = 1;
    public static final int ACTION_WITHDRAW_ALL = 2;

    public static final class Holder {
        public int tier;
        public ItemStack[] slots;

        public Holder(int tier) {
            this.tier = tier;
            int cap = Math.max(1, SoulToolData.capacityOfTier(tier));
            this.slots = new ItemStack[cap];
            for (int i = 0; i < cap; i++) this.slots[i] = ItemStack.EMPTY;
        }
    }

    private static final Map<UUID, Holder> DATA = new HashMap<>();
    private static boolean loaded = false;
    private static boolean dirty = false;

    private static void markDirty() {
        dirty = true;
    }

    /** 每 20 tick 批量落盘一次（安装/卸载/停服仍立即保存），减少连续存取时的主线程磁盘写入。 */
    public static void tick(MinecraftServer server) {
        if (!dirty) return;
        if (server.getTicks() % 20 == 0) save(server);
    }

    public static int tierOf(MinecraftServer server, ServerPlayerEntity player) {
        int t = SoulBoneManager.readScore(player, SCORE_TOOL);
        return SoulToolData.isTier(t) ? t : 0;
    }

    public static Holder holder(MinecraftServer server, ServerPlayerEntity player, int tier) {
        ensureLoaded(server);
        UUID id = player.getUuid();
        Holder h = DATA.get(id);
        int cap = Math.max(1, SoulToolData.capacityOfTier(tier));
        if (h == null || h.tier != tier || h.slots == null || h.slots.length != cap) {
            Holder nh = new Holder(tier);
            if (h != null && h.slots != null) {
                int keep = Math.min(h.slots.length, nh.slots.length);
                for (int i = 0; i < keep; i++) {
                    nh.slots[i] = h.slots[i] == null ? ItemStack.EMPTY : h.slots[i];
                }
                // 降档时超出新容量的物品退回玩家，不能直接丢弃
                for (int i = keep; i < h.slots.length; i++) {
                    ItemStack overflow = h.slots[i];
                    if (overflow != null && !overflow.isEmpty()) {
                        SoulBoneManager.giveOrDrop(player, overflow.copy());
                    }
                }
            }
            DATA.put(id, nh);
            h = nh;
            markDirty();
        }
        return h;
    }

    private static File dataFile(MinecraftServer server) {
        return server.getSavePath(WorldSavePath.ROOT).resolve("douluo_soultool.dat").toFile();
    }

    public static void ensureLoaded(MinecraftServer server) {
        if (loaded) return;
        loaded = true;
        try {
            File f = dataFile(server);
            if (!f.exists()) return;
            NbtCompound root = net.minecraft.nbt.NbtIo.read(f);
            if (root == null) return;
            for (String key : root.getKeys()) {
                try {
                    UUID id = UUID.fromString(key);
                    NbtCompound c = root.getCompound(key);
                    int tier = c.getInt("Tier");
                    if (!SoulToolData.isTier(tier)) continue;
                    Holder h = new Holder(tier);
                    NbtList list = c.getList("Items", 10);
                    for (int i = 0; i < Math.min(h.slots.length, list.size()); i++) {
                        NbtCompound sc = list.getCompound(i);
                        if (sc.contains("id")) {
                            try {
                                ItemStack st = ItemStack.fromNbt(sc);
                                h.slots[i] = st == null ? ItemStack.EMPTY : st;
                            } catch (Throwable ignored) {
                                h.slots[i] = ItemStack.EMPTY;
                            }
                        }
                    }
                    DATA.put(id, h);
                } catch (Throwable ignored) {
                }
            }
        } catch (Throwable ignored) {
        }
    }

    public static void save(MinecraftServer server) {
        try {
            NbtCompound root = new NbtCompound();
            for (Map.Entry<UUID, Holder> e : DATA.entrySet()) {
                Holder h = e.getValue();
                if (h == null || !SoulToolData.isTier(h.tier)) continue;
                NbtCompound c = new NbtCompound();
                c.putInt("Tier", h.tier);
                NbtList list = new NbtList();
                for (ItemStack st : h.slots) {
                    if (st == null || st.isEmpty()) {
                        list.add(new NbtCompound());
                    } else {
                        list.add(st.writeNbt(new NbtCompound()));
                    }
                }
                c.put("Items", list);
                root.put(e.getKey().toString(), c);
            }
            File f = dataFile(server);
            File dir = f.getParentFile();
            if (dir != null && !dir.exists()) dir.mkdirs();
            // 先写临时文件再原子替换，避免服务器崩溃/断电时把魂导器数据写成半截 NBT
            File tmp = new File(dir, f.getName() + ".tmp");
            net.minecraft.nbt.NbtIo.write(root, tmp);
            try {
                java.nio.file.Files.move(tmp.toPath(), f.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            } catch (Throwable moveErr) {
                java.nio.file.Files.deleteIfExists(f.toPath());
                java.nio.file.Files.move(tmp.toPath(), f.toPath(), java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            }
            dirty = false;
        } catch (Throwable ignored) {
        }
    }

    public static void onServerStarted(MinecraftServer server) {
        loaded = false;
        dirty = false;
        DATA.clear();
        ensureLoaded(server);
    }

    public static void onServerStopping(MinecraftServer server) {
        save(server);
        DATA.clear();
        loaded = false;
        dirty = false;
    }

    // ------------------------------------------------------------------ 安装 / 卸载

    public static void handleSlotPacket(MinecraftServer server, ServerPlayerEntity player, int action) {
        switch (action) {
            case SLOT_INSTALL -> installFromInventory(server, player, false);
            case SLOT_OPEN -> {
                if (tierOf(server, player) > 0) {
                    sync(server, player);
                } else {
                    player.sendMessage(Text.literal("§e尚未安装魂导器：请先在背包界面左键魂导器槽位安装。"), true);
                }
            }
            case SLOT_UNINSTALL -> uninstall(server, player);
            default -> {
            }
        }
    }

    /** 右键手持魂导器：未安装则直接安装，已安装则提示。 */
    public static boolean handleItemUse(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {
        if (tierOf(server, player) > 0) {
            player.sendMessage(Text.literal("§e已安装魂导器：按 E 打开背包，左键魂导器槽位可打开存储空间。"), true);
            return true;
        }
        return installFromInventory(server, player, true);
    }

    public static boolean installFromInventory(MinecraftServer server, ServerPlayerEntity player, boolean preferHeld) {
        if (tierOf(server, player) > 0) {
            player.sendMessage(Text.literal("§c魂导器槽位只能安装 1 个魂导器，请先在背包界面右键槽位卸下当前魂导器。"), true);
            return false;
        }
        var inv = player.getInventory();
        ItemStack chosen = ItemStack.EMPTY;
        int chosenTier = 0;
        if (preferHeld) {
            ItemStack held = player.getMainHandStack();
            int t = SoulToolData.tierOfCmd(CustomItems.cmdOf(held));
            if (t > 0) {
                chosen = held;
                chosenTier = t;
            }
        }
        if (chosen.isEmpty()) {
            for (int i = 0; i < inv.size(); i++) {
                ItemStack st = inv.getStack(i);
                if (st == null || st.isEmpty()) continue;
                int t = SoulToolData.tierOfCmd(CustomItems.cmdOf(st));
                if (t > chosenTier) {
                    chosen = st;
                    chosenTier = t;
                }
            }
        }
        if (chosen.isEmpty() || chosenTier <= 0) {
            player.sendMessage(Text.literal("§c背包中没有可安装的魂导器（可在魂导器阁购买）。"), true);
            return false;
        }
        chosen.decrement(1);
        SoulBoneManager.setScore(server, player, SCORE_TOOL, chosenTier);
        Holder h = holder(server, player, chosenTier);
        h.tier = chosenTier;
        save(server);
        player.sendMessage(Text.literal("§a已安装魂导器：§6" + SoulToolData.nameOfTier(chosenTier)
                + "§a（存储空间 +" + SoulToolData.capacityOfTier(chosenTier) + " 格）。按 E 左键槽位打开存储空间。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.BLOCK_ENCHANTMENT_TABLE_USE, SoundCategory.PLAYERS, 0.7f, 1.2f);
        sync(server, player);
        return true;
    }

    /** 调试 / 探针用：直接安装指定档位（不消耗背包物品）。 */
    public static void debugInstall(MinecraftServer server, ServerPlayerEntity player, int tier) {
        if (!SoulToolData.isTier(tier)) return;
        SoulBoneManager.setScore(server, player, SCORE_TOOL, tier);
        Holder h = holder(server, player, tier);
        h.tier = tier;
        save(server);
        sync(server, player);
    }

    public static void uninstall(MinecraftServer server, ServerPlayerEntity player) {
        int tier = tierOf(server, player);
        if (tier <= 0) {
            player.sendMessage(Text.literal("§7魂导器槽位当前为空。"), true);
            return;
        }
        Holder h = holder(server, player, tier);
        if (h != null && h.slots != null) {
            for (int i = 0; i < h.slots.length; i++) {
                ItemStack st = h.slots[i];
                if (st == null || st.isEmpty()) continue;
                ItemStack copy = st.copy();
                player.getInventory().insertStack(copy);
                if (!copy.isEmpty()) {
                    player.dropItem(copy, false);
                }
                h.slots[i] = ItemStack.EMPTY;
            }
        }
        DATA.remove(player.getUuid());
        SoulBoneManager.setScore(server, player, SCORE_TOOL, 0);
        SoulBoneManager.giveOrDrop(player, CustomItems.makeStack(SoulToolData.cmdOfTier(tier), 1));
        save(server);
        player.sendMessage(Text.literal("§a已卸下魂导器：" + SoulToolData.nameOfTier(tier)
                + "，存储空间内的物品已退回背包（背包满则掉落脚下）。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.ITEM_ARMOR_EQUIP_LEATHER, SoundCategory.PLAYERS, 0.8f, 0.9f);
        sync(server, player);
    }

    // ------------------------------------------------------------------ 存取操作

    public static void handleActionPacket(MinecraftServer server, ServerPlayerEntity player, int action, int index, boolean half) {
        int tier = tierOf(server, player);
        if (tier <= 0) {
            sync(server, player);
            return;
        }
        switch (action) {
            case ACTION_DEPOSIT -> deposit(server, player, index, half);
            case ACTION_WITHDRAW -> withdraw(server, player, index, half);
            case ACTION_WITHDRAW_ALL -> withdrawAll(server, player);
            default -> {
            }
        }
    }

    public static boolean deposit(MinecraftServer server, ServerPlayerEntity player, int invIndex, boolean half) {
        int tier = tierOf(server, player);
        if (tier <= 0) return false;
        var inv = player.getInventory();
        if (invIndex < 0 || invIndex >= inv.size()) return false;
        ItemStack src = inv.getStack(invIndex);
        if (src == null || src.isEmpty()) return false;
        if (WuhunManager.isWuhunWeapon(src)) {
            player.sendMessage(Text.literal("§c武魂凝成的武器不能存入魂导器。"), true);
            return false;
        }
        int move = half ? Math.max(1, (src.getCount() + 1) / 2) : src.getCount();
        ItemStack moving = src.copy();
        moving.setCount(move);
        Holder h = holder(server, player, tier);
        int leftover = mergeIntoStorage(h, moving);
        int moved = move - leftover;
        if (moved <= 0) {
            player.sendMessage(Text.literal("§c魂导器存储空间已满！"), true);
            return false;
        }
        src.decrement(moved);
        if (src.isEmpty()) inv.setStack(invIndex, ItemStack.EMPTY);
        markDirty();
        sync(server, player);
        return true;
    }

    /** 把 moving 合入魂导器空间，返回未能放入的数量（会修改 moving 的 count）。 */
    private static int mergeIntoStorage(Holder h, ItemStack moving) {
        int left = moving.getCount();
        int max = Math.max(1, moving.getMaxCount());
        for (int i = 0; i < h.slots.length && left > 0; i++) {
            ItemStack st = h.slots[i];
            if (st == null || st.isEmpty()) continue;
            if (!sameItem(st, moving)) continue;
            int can = Math.min(left, max - st.getCount());
            if (can > 0) {
                st.increment(can);
                left -= can;
            }
        }
        for (int i = 0; i < h.slots.length && left > 0; i++) {
            ItemStack st = h.slots[i];
            if (st == null || st.isEmpty()) {
                int put = Math.min(left, max);
                ItemStack nw = moving.copy();
                nw.setCount(put);
                h.slots[i] = nw;
                left -= put;
            }
        }
        moving.setCount(left);
        return left;
    }

    private static boolean sameItem(ItemStack a, ItemStack b) {
        if (a == null || b == null || a.isEmpty() || b.isEmpty()) return false;
        if (!ItemStack.areItemsEqual(a, b)) return false;
        return Objects.equals(a.getNbt(), b.getNbt());
    }

    public static boolean withdraw(MinecraftServer server, ServerPlayerEntity player, int slotIndex, boolean half) {
        int tier = tierOf(server, player);
        if (tier <= 0) return false;
        Holder h = holder(server, player, tier);
        if (slotIndex < 0 || slotIndex >= h.slots.length) return false;
        ItemStack st = h.slots[slotIndex];
        if (st == null || st.isEmpty()) return false;
        int take = half ? Math.max(1, (st.getCount() + 1) / 2) : st.getCount();
        ItemStack moving = st.copy();
        moving.setCount(take);
        player.getInventory().insertStack(moving);
        int moved = take - moving.getCount();
        if (moved <= 0) {
            player.sendMessage(Text.literal("§c背包已满，无法取出该物品。"), true);
            return false;
        }
        st.decrement(moved);
        if (st.isEmpty()) h.slots[slotIndex] = ItemStack.EMPTY;
        markDirty();
        sync(server, player);
        return true;
    }

    public static int withdrawAll(MinecraftServer server, ServerPlayerEntity player) {
        int tier = tierOf(server, player);
        if (tier <= 0) return 0;
        Holder h = holder(server, player, tier);
        int movedTotal = 0;
        for (int i = 0; i < h.slots.length; i++) {
            ItemStack st = h.slots[i];
            if (st == null || st.isEmpty()) continue;
            int before = st.getCount();
            ItemStack moving = st.copy();
            player.getInventory().insertStack(moving);
            int remain = moving.getCount();
            int moved = before - remain;
            movedTotal += moved;
            if (moved > 0) {
                st.setCount(remain);
                if (st.isEmpty()) h.slots[i] = ItemStack.EMPTY;
            }
        }
        if (movedTotal > 0) {
            markDirty();
            sync(server, player);
            player.sendMessage(Text.literal("§a已从魂导器取出 " + movedTotal + " 件物品。"), true);
        } else {
            player.sendMessage(Text.literal("§7魂导器空间为空，或背包已满。"), true);
        }
        return movedTotal;
    }

    // ------------------------------------------------------------------ 同步

    public static void sync(MinecraftServer server, ServerPlayerEntity player) {
        if (player == null) return;
        int tier = tierOf(server, player);
        try {
            if (!DouluoUiMod.hasUiClient(player)) return;
            sendSync(server, player, tier);
        } catch (Throwable ignored) {
        }
    }

    /** 探针 / 调试用：无论是否握手都强制发送同步包。 */
    public static void sendSync(MinecraftServer server, ServerPlayerEntity player, int tier) {
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(tier);
        if (tier > 0) {
            Holder h = holder(server, player, tier);
            buf.writeInt(h.slots.length);
            NbtCompound root = new NbtCompound();
            NbtList list = new NbtList();
            for (ItemStack st : h.slots) {
                list.add(st == null || st.isEmpty() ? new NbtCompound() : st.writeNbt(new NbtCompound()));
            }
            root.put("Items", list);
            buf.writeNbt(root);
        }
        ServerPlayNetworking.send(player, DouluoUiMod.TOOL_SYNC_CHANNEL, buf);
    }

    /** 玩家离线时若还有未落盘改动，立即保存一次。 */
    public static void onDisconnect(ServerPlayerEntity player) {
        if (player == null || !dirty) return;
        MinecraftServer server = player.getServer();
        if (server != null) save(server);
    }

    /** 探针/调试输出：返回玩家魂导器状态摘要。 */
    public static String debugInfo(MinecraftServer server, ServerPlayerEntity player) {
        int tier = tierOf(server, player);
        if (tier <= 0) return "tier=0";
        Holder h = holder(server, player, tier);
        int used = 0;
        int total = 0;
        for (ItemStack st : h.slots) {
            if (st != null && !st.isEmpty()) {
                used++;
                total += st.getCount();
            }
        }
        return "tier=" + tier + " cap=" + h.slots.length + " used=" + used + " items=" + total;
    }
}