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

import java.io.*;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import net.minecraft.nbt.NbtElement;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtTagSizeTracker;
import net.minecraft.entity.player.PlayerInventory;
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
    private static MinecraftServer owner;
    private static boolean readable;
    private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("douluoui/soultool");
    // Match the read limit on write, so a successful transaction is reloadable.
    private static final long LIMIT = 64L << 20;

    /** Transfers are committed before the player inventory is touched. */
    public static void tick(MinecraftServer server) {}

    public static int tierOf(MinecraftServer server, ServerPlayerEntity player) {
        int t = SoulBoneManager.readScore(player, SCORE_TOOL);
        return SoulToolData.isTier(t) ? t : 0;
    }

    public static Holder holder(MinecraftServer server, ServerPlayerEntity player, int tier) {
        ensureLoaded(server);
        if (owner != server || !readable || !SoulToolData.isTier(tier)) {
            player.sendMessage(Text.literal("§c魂导器存档无法读取，已禁止存取。请检查服务器日志。"), true);
            return null;
        }
        Holder h = DATA.get(player.getUuid());
        if (h == null) return new Holder(tier);
        if (h.tier != tier) {
            player.sendMessage(Text.literal("§c魂导器档位与存档不一致，已保留原物品，请联系管理员。"), true);
            return null;
        }
        return h;
    }

    private static File dataFile(MinecraftServer server) {
        return server.getSavePath(WorldSavePath.ROOT).resolve("douluo_soultool.dat").toFile();
    }

    public static void ensureLoaded(MinecraftServer server) {
        if (owner != null) return;
        owner = server;
        readable = false;
        DATA.clear();
        File file = dataFile(server);
        try {
            if (Files.notExists(file.toPath())) { readable = true; return; }
            NbtCompound root;
            try (var input = new DataInputStream(new BufferedInputStream(Files.newInputStream(file.toPath())))) {
                root = NbtIo.read(input, new NbtTagSizeTracker(LIMIT));
                if (root == null || input.read() != -1) throw new IOException("Invalid storage file");
            }
            Map<UUID, Holder> staged = new HashMap<>();
            for (String key : root.getKeys()) {
                UUID id = UUID.fromString(key);
                NbtCompound c = root.getCompound(key);
                int tier = c.getInt("Tier");
                if (!id.toString().equalsIgnoreCase(key) || staged.containsKey(id) || !SoulToolData.isTier(tier))
                    throw new IOException("Invalid owner or tier: " + key);
                Holder h = new Holder(tier);
                NbtList list = c.getList("Items", NbtElement.COMPOUND_TYPE);
                if (list.size() != h.slots.length) throw new IOException("Wrong slot count: " + key);
                for (int i = 0; i < list.size(); i++) {
                    NbtCompound item = list.getCompound(i);
                    if (item.isEmpty()) continue;
                    ItemStack stack = ItemStack.fromNbt(item);
                    if (stack.isEmpty() || stack.getCount() != item.getInt("Count")
                            || (item.contains("tag") && !item.contains("tag", NbtElement.COMPOUND_TYPE)))
                        throw new IOException("Unreadable item: " + key + " slot " + i);
                    h.slots[i] = stack;
                }
                staged.put(id, h);
            }
            DATA.putAll(staged);
            readable = true;
        } catch (IOException | RuntimeException failure) {
            LOG.error("Soul tool storage disabled. Original file preserved: " + file, failure);
        }
    }

    private static boolean persist(MinecraftServer server) {
        if (owner != server || !readable) return false;
        File target = dataFile(server);
        try {
            NbtCompound root = new NbtCompound();
            for (var e : DATA.entrySet()) {
                Holder h = e.getValue();
                NbtCompound c = new NbtCompound();
                c.putInt("Tier", h.tier);
                NbtList list = new NbtList();
                for (ItemStack st : h.slots)
                    list.add(st.isEmpty() ? new NbtCompound() : st.writeNbt(new NbtCompound()));
                c.put("Items", list);
                root.put(e.getKey().toString(), c);
            }
            if (root.getSizeInBytes() > LIMIT) throw new IOException("Storage exceeds NBT read limit");
            var dir = target.getParentFile().toPath();
            Files.createDirectories(dir);
            var tmp = Files.createTempFile(dir, "douluo_soultool-", ".tmp");
            try {
                try (var file = new FileOutputStream(tmp.toFile());
                     var output = new DataOutputStream(new BufferedOutputStream(file))) {
                    NbtIo.write(root, output);
                    output.flush();
                    file.getFD().sync();
                }
                Files.move(tmp, target.toPath(), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
            } catch (IOException | RuntimeException failure) {
                try { Files.deleteIfExists(tmp); }
                catch (IOException cleanup) { failure.addSuppressed(cleanup); }
                throw failure;
            }
            return true;
        } catch (IOException | RuntimeException failure) {
            LOG.error("Could not commit soul tool storage: " + target, failure);
            return false;
        }
    }

    private static boolean commit(MinecraftServer server, ServerPlayerEntity player, Holder replacement) {
        UUID id = player.getUuid();
        Holder old = replacement == null ? DATA.remove(id) : DATA.put(id, replacement);
        if (persist(server)) return true;
        if (old == null) DATA.remove(id);
        else DATA.put(id, old);
        player.sendMessage(Text.literal("§c魂导器保存失败，操作已取消，物品未转移。"), true);
        return false;
    }

    public static void save(MinecraftServer server) { persist(server); }

    public static void onServerStarted(MinecraftServer server) {
        owner = null;
        ensureLoaded(server);
    }

    public static void onServerStopping(MinecraftServer server) {
        if (owner != server) return;
        DATA.clear();
        owner = null;
        readable = false;
    }

    // ------------------------------------------------------------------ 安装 / 卸载

    private static boolean acceptsPacket(MinecraftServer server, ServerPlayerEntity player) {
        return player.isAlive() && !player.isRemoved() && !player.isSpectator()
                && player.currentScreenHandler == player.playerScreenHandler
                && server.getPlayerManager().getPlayer(player.getUuid()) == player;
    }

    public static void handleSlotPacket(MinecraftServer server, ServerPlayerEntity player, int action) {
        if (!acceptsPacket(server, player)) return;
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
            player.sendMessage(Text.literal("§e已安装魂导器：按 ").append(Text.keybind("key.inventory")).append(" 打开背包，左键魂导器槽位可打开存储空间。"), true);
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
            for (int i = 0; i < PlayerInventory.MAIN_SIZE; i++) {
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
        Holder h = holder(server, player, chosenTier);
        if (h == null || !commit(server, player, h)) return false;
        SoulBoneManager.setScore(server, player, SCORE_TOOL, chosenTier);
        chosen.decrement(1);
        inv.markDirty();
        player.sendMessage(Text.literal("§a已安装魂导器：§6" + SoulToolData.nameOfTier(chosenTier)
                + "§a（存储空间 +" + SoulToolData.capacityOfTier(chosenTier) + " 格）。按 ").append(Text.keybind("key.inventory")).append(" 左键槽位打开存储空间。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.BLOCK_ENCHANTMENT_TABLE_USE, SoundCategory.PLAYERS, 0.7f, 1.2f);
        sync(server, player);
        return true;
    }

    /** 调试 / 探针用：直接安装指定档位（不消耗背包物品）。 */
    public static void debugInstall(MinecraftServer server, ServerPlayerEntity player, int tier) {
        if (!SoulToolData.isTier(tier)) return;
        Holder h = holder(server, player, tier);
        if (h == null || !commit(server, player, h)) return;
        SoulBoneManager.setScore(server, player, SCORE_TOOL, tier);
        sync(server, player);
    }

    public static void uninstall(MinecraftServer server, ServerPlayerEntity player) {
        int tier = tierOf(server, player);
        if (tier <= 0) {
            player.sendMessage(Text.literal("§7魂导器槽位当前为空。"), true);
            return;
        }
        Holder h = holder(server, player, tier);
        if (h == null || !commit(server, player, null)) return;
        SoulBoneManager.setScore(server, player, SCORE_TOOL, 0);
        for (ItemStack st : h.slots) {
            if (!st.isEmpty() && !WuhunManager.isWuhunWeapon(st)) SoulBoneManager.giveOrDrop(player, st);
        }
        SoulBoneManager.giveOrDrop(player, CustomItems.makeStack(SoulToolData.cmdOfTier(tier), 1));
        player.sendMessage(Text.literal("§a已卸下魂导器：" + SoulToolData.nameOfTier(tier)
                + "，存储空间内的物品已退回背包（背包满则掉落脚下）。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.ITEM_ARMOR_EQUIP_LEATHER, SoundCategory.PLAYERS, 0.8f, 0.9f);
        sync(server, player);
    }

    // ------------------------------------------------------------------ 存取操作

    public static void handleActionPacket(MinecraftServer server, ServerPlayerEntity player, int action, int index, boolean half) {
        if (!acceptsPacket(server, player)) return;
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
        if (invIndex < 0 || invIndex >= PlayerInventory.MAIN_SIZE) return false;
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
        if (h == null) return false;
        Holder staged = copyOf(h);
        int leftover = mergeIntoStorage(staged.slots, moving);
        int moved = move - leftover;
        if (moved <= 0) {
            player.sendMessage(Text.literal("§c魂导器存储空间已满！"), true);
            return false;
        }
        if (!commit(server, player, staged)) return false;
        src.decrement(moved);
        if (src.isEmpty()) inv.setStack(invIndex, ItemStack.EMPTY);
        inv.markDirty();
        sync(server, player);
        return true;
    }

    /** 把 moving 合入魂导器空间，返回未能放入的数量（会修改 moving 的 count）。 */
    private static int mergeIntoStorage(ItemStack[] slots, ItemStack moving) {
        int left = moving.getCount();
        int max = Math.max(1, moving.getMaxCount());
        for (int i = 0; i < slots.length && left > 0; i++) {
            ItemStack st = slots[i];
            if (st == null || st.isEmpty()) continue;
            if (!sameItem(st, moving)) continue;
            int can = Math.min(left, max - st.getCount());
            if (can > 0) {
                st.increment(can);
                left -= can;
            }
        }
        for (int i = 0; i < slots.length && left > 0; i++) {
            ItemStack st = slots[i];
            if (st == null || st.isEmpty()) {
                int put = Math.min(left, max);
                ItemStack nw = moving.copy();
                nw.setCount(put);
                slots[i] = nw;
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

    private static Holder copyOf(Holder h) {
        Holder staged = new Holder(h.tier);
        for (int i = 0; i < h.slots.length; i++) staged.slots[i] = h.slots[i].copy();
        return staged;
    }

    public static boolean withdraw(MinecraftServer server, ServerPlayerEntity player, int slotIndex, boolean half) {
        return slotIndex >= 0 && transferOut(server, player, slotIndex, half) > 0;
    }

    public static int withdrawAll(MinecraftServer server, ServerPlayerEntity player) {
        return transferOut(server, player, -1, false);
    }

    private static int transferOut(MinecraftServer server, ServerPlayerEntity player, int slot, boolean half) {
        int tier = tierOf(server, player);
        if (tier <= 0) return 0;
        Holder h = holder(server, player, tier);
        if (h == null || slot >= h.slots.length) return 0;
        // Simulate the actual fit. Vanilla insertStack can void overflow in creative mode.
        var inv = player.getInventory();
        ItemStack[] bag = new ItemStack[PlayerInventory.MAIN_SIZE];
        for (int i = 0; i < bag.length; i++) bag[i] = inv.getStack(i).copy();
        Holder staged = copyOf(h);
        int total = 0;
        for (int i = 0; i < staged.slots.length; i++) {
            if (slot >= 0 && i != slot) continue;
            ItemStack st = staged.slots[i];
            if (st.isEmpty() || WuhunManager.isWuhunWeapon(st)) continue;
            int take = half ? (st.getCount() + 1) / 2 : st.getCount();
            int moved = take - mergeIntoStorage(bag, st.copyWithCount(take));
            st.decrement(moved);
            total += moved;
        }
        if (total == 0) {
            player.sendMessage(Text.literal("§7魂导器空间为空，或背包已满。"), true);
            return 0;
        }
        if (!commit(server, player, staged)) return 0;
        for (int i = 0; i < bag.length; i++) {
            if (!ItemStack.areEqual(inv.getStack(i), bag[i])) inv.setStack(i, bag[i]);
        }
        inv.markDirty();
        sync(server, player);
        if (slot < 0) player.sendMessage(Text.literal("§a已从魂导器取出 " + total + " 件物品。"), true);
        return total;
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
        Holder h = tier > 0 ? holder(server, player, tier) : null;
        if (tier > 0 && h == null) return;
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(tier);
        if (tier > 0) {
            buf.writeInt(h.slots.length);
            NbtCompound root = new NbtCompound();
            NbtList list = new NbtList();
            for (ItemStack st : h.slots) {
                // The UI only needs an icon and count. Never change the saved stack.
                if (!st.isEmpty() && st.hasNbt() && st.getNbt().getSizeInBytes() > 4096) {
                    ItemStack icon = new ItemStack(st.getItem(), st.getCount());
                    int cmd = CustomItems.cmdOf(st);
                    if (cmd > 0) icon.getOrCreateNbt().putInt("CustomModelData", cmd);
                    list.add(icon.writeNbt(new NbtCompound()));
                } else list.add(st.isEmpty() ? new NbtCompound() : st.writeNbt(new NbtCompound()));
            }
            root.put("Items", list);
            buf.writeNbt(root);
        }
        ServerPlayNetworking.send(player, DouluoUiMod.TOOL_SYNC_CHANNEL, buf);
    }

    public static void onDisconnect(ServerPlayerEntity player) {}

    /** 探针/调试输出：返回玩家魂导器状态摘要。 */
    public static String debugInfo(MinecraftServer server, ServerPlayerEntity player) {
        int tier = tierOf(server, player);
        if (tier <= 0) return "tier=0";
        Holder h = holder(server, player, tier);
        if (h == null) return "storage unavailable";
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
