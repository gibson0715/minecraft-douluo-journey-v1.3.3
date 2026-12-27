package com.douluo.ui;

import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * v15 器武魂手持武器管理器（服务端）：
 * - 昊天锤（武魂 1）与七杀剑（武魂 5）按 G 召唤武魂后，由数据包打上 dl_wuhun_on + dl_weapon_on + dl_weapon_wN 标签；
 * - 本管理器把玩家主手临时替换为带 CustomModelData=1000+武魂号 的雪球武器（资源包渲染为 S 级 3D 精模武器），
 *   原主手物品按槽位保存，关闭武魂 / 退出游戏时原样归还，绝不吞物品、绝不丢失手持武器；
 * - 该武器右键被 DouluoUiMod 的 UseItemCallback 拦截，不会被当作雪球扔出；左键轻/重击沿用原 AttackEntityCallback 逻辑。
 *
 * V1.5.0 加固（Terence 审计 P0-9 / P0-16）：
 * - 原主手物品同时内嵌到临时武器的 NBT（dl_saved_orig）里：即使服务器崩溃 / 强杀导致内存 SAVED 丢失，收回武魂时也能从武器自身还原原物品；
 * - F 键副手交换 / 背包界面拖动把武魂武器挪到别的槽位时，不再直接清空该槽位（旧版会把副手物品吞掉），而是把武器与主手物品对调回原位。
 */
public final class WuhunManager {
    private static final Map<UUID, Map<Integer, ItemStack>> SAVED = new HashMap<>();
    /** V1.4.1 双模式：战斗态锁定的快捷栏槽位（进入战斗时记录，退出战斗时清除）。 */
    private static final Map<UUID, Integer> LOCKED_SLOT = new HashMap<>();

    private static final String KEY_WID = "dl_wuhun_weapon";
    private static final String KEY_SAVED_ORIG = "dl_saved_orig";

    private static final String[] WEAPON_NAMES = {
            "", "昊天锤", "", "", "", "七杀剑"
    };

    private WuhunManager() {
    }

    public static boolean isWuhunWeapon(ItemStack stack) {
        if (stack == null || stack.isEmpty() || !stack.hasNbt()) {
            return false;
        }
        NbtCompound nbt = stack.getNbt();
        return nbt != null && nbt.contains(KEY_WID);
    }

    private static int weaponId(ItemStack stack) {
        if (!isWuhunWeapon(stack)) return 0;
        NbtCompound nbt = stack.getNbt();
        return nbt == null ? 0 : nbt.getInt(KEY_WID);
    }

    /** 从临时武器 NBT 里取回被替换的原主手物品（崩溃恢复用）；没有则返回 null。 */
    private static ItemStack embeddedOriginal(ItemStack weapon) {
        if (!isWuhunWeapon(weapon)) return null;
        NbtCompound nbt = weapon.getNbt();
        if (nbt == null || !nbt.contains(KEY_SAVED_ORIG)) return null;
        NbtCompound orig = nbt.getCompound(KEY_SAVED_ORIG);
        if (orig.isEmpty()) return null;
        ItemStack st = ItemStack.fromNbt(orig);
        return st.isEmpty() ? null : st;
    }

    private static int taggedWeaponId(ServerPlayerEntity player) {
        for (int i = 1; i <= 16; i++) {
            if (player.getCommandTags().contains("dl_weapon_w" + i)) {
                return i;
            }
        }
        return 0;
    }

    private static ItemStack createWeapon(int wid, ItemStack original) {
        ItemStack stack = new ItemStack(Items.SNOWBALL);
        NbtCompound nbt = stack.getOrCreateNbt();
        nbt.putInt("CustomModelData", 1000 + wid);
        nbt.putInt(KEY_WID, wid);
        if (original != null && !original.isEmpty()) {
            NbtCompound on = new NbtCompound();
            original.writeNbt(on);
            nbt.put(KEY_SAVED_ORIG, on);
        }
        String name = (wid >= 1 && wid < WEAPON_NAMES.length && !WEAPON_NAMES[wid].isEmpty())
                ? WEAPON_NAMES[wid] : "器武魂";
        stack.setCustomName(Text.literal("◈ " + name).formatted(Formatting.GOLD, Formatting.BOLD));
        return stack;
    }

    public static void tick(MinecraftServer server) {
        boolean sweep = server.getTicks() % 20 == 0;
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            // V1.4.1 双模式：战斗态锁定快捷栏选中槽位（服务端强制，忽略滚轮 / 数字键切槽，器武魂临时武器不会被搬走）
            if (player.getCommandTags().contains("dl_wuhun_on")) {
                Integer locked = LOCKED_SLOT.get(player.getUuid());
                if (locked == null) {
                    locked = player.getInventory().selectedSlot;
                    LOCKED_SLOT.put(player.getUuid(), locked);
                }
                if (player.getInventory().selectedSlot != locked) {
                    player.getInventory().selectedSlot = locked;
                }
            } else {
                LOCKED_SLOT.remove(player.getUuid());
            }
            boolean weaponOn = player.getCommandTags().contains("dl_wuhun_on")
                    && player.getCommandTags().contains("dl_weapon_on");
            int wid = taggedWeaponId(player);
            if (weaponOn && (wid == 1 || wid == 5)) {
                ensureWeapon(player, wid, server.getTicks() % 40 == 0);
            } else if (SAVED.containsKey(player.getUuid()) || sweep) {
                // 只有真的收过主手物品、或每秒一次兜底清扫时才遍历 41 格背包
                restore(player);
            }
        }
    }

    private static void ensureWeapon(ServerPlayerEntity player, int wid, boolean sweep) {
        var inventory = player.getInventory();
        int selected = inventory.selectedSlot;
        ItemStack hand = inventory.getMainHandStack();
        // 快捷路径：主手已经是正确的武魂武器时不再每 tick 全背包扫描（每 40 tick 才兜底清理一次其他槽位）
        if (!sweep && isWuhunWeapon(hand) && weaponId(hand) == wid) {
            return;
        }
        Map<Integer, ItemStack> saved = SAVED.computeIfAbsent(player.getUuid(), k -> new HashMap<>());

        // 其他槽位（含副手 40 号槽）出现武魂武器：
        //  - 有保存记录：换回原物品；
        //  - 没有保存记录：说明玩家用 F 交换副手 / 背包里拖动把武器挪走了 —— 不能直接清空（会吞掉副手物品），
        //    而是把该槽位的物品和主手对调，武器回到主手、副手物品回到它原来的槽位。
        for (int slot = 0; slot < inventory.size(); slot++) {
            if (slot == selected) continue;
            ItemStack stack = inventory.getStack(slot);
            if (!isWuhunWeapon(stack)) continue;
            ItemStack original = saved.remove(slot);
            if (original != null) {
                inventory.setStack(slot, original);
                continue;
            }
            ItemStack weaponInSlot = stack.copy();
            inventory.setStack(slot, hand.copy());
            inventory.setStack(selected, weaponInSlot);
            hand = inventory.getMainHandStack();
            inventory.markDirty();
            player.playerScreenHandler.syncState();
        }

        if (isWuhunWeapon(hand) && weaponId(hand) == wid) {
            if (!sweep) return;
            // 兜底：主手已是正确武器但 NBT 里没有内嵌原物（旧版存档升级）→ 用 SAVED 记录补齐
            if (embeddedOriginal(hand) == null && saved.containsKey(selected)) {
                ItemStack weapon = createWeapon(wid, saved.get(selected));
                inventory.setStack(selected, weapon);
                inventory.markDirty();
                player.playerScreenHandler.syncState();
            }
            return;
        }
        if (!isWuhunWeapon(hand)) {
            // 按槽位保存原物品；若同一槽位此前已保存过（如死亡后背包清空）则保留原记录
            saved.putIfAbsent(selected, hand.copy());
        }
        ItemStack originalForWeapon = saved.get(selected);
        ItemStack weapon = createWeapon(wid, originalForWeapon);
        inventory.setStack(selected, weapon);
        inventory.markDirty();
        player.playerScreenHandler.syncState();
    }

    /** 关闭武魂 / 退服 / 停服：归还被替换的主手物品并清理所有武魂武器。 */
    public static void restore(ServerPlayerEntity player) {
        restore(player, true);
    }

    private static void restore(ServerPlayerEntity player, boolean sweep) {
        Map<Integer, ItemStack> saved = SAVED.remove(player.getUuid());
        if (saved == null && !sweep) {
            return;
        }
        var inventory = player.getInventory();
        boolean changed = false;
        // 第一轮：把槽位里的武魂武器换回原物品 —— 优先用内存 SAVED，其次用武器 NBT 内嵌的原物（崩溃恢复）
        for (int slot = 0; slot < inventory.size(); slot++) {
            ItemStack stack = inventory.getStack(slot);
            if (!isWuhunWeapon(stack)) continue;
            ItemStack orig = saved != null ? saved.remove(slot) : null;
            if (orig == null) {
                orig = embeddedOriginal(stack);
                if (orig != null && saved != null && !saved.isEmpty()) {
                    // 内嵌原物与 SAVED 里某条记录是同一件物品（F 交换后直接收回武魂）→ 删掉记录避免复制
                    final ItemStack recovered = orig;
                    saved.values().removeIf(v -> v != null && ItemStack.areEqual(v, recovered));
                }
            }
            inventory.setStack(slot, orig != null ? orig : ItemStack.EMPTY);
            changed = true;
        }
        // 第二轮：还有剩余保存记录（武器因死亡消失等）→ 空槽放回，否则丢给玩家，绝不吞物品
        if (saved != null) {
            for (Map.Entry<Integer, ItemStack> entry : saved.entrySet()) {
                int slot = entry.getKey();
                ItemStack original = entry.getValue();
                if (original == null || original.isEmpty()) continue;
                if (slot >= 0 && slot < inventory.size() && inventory.getStack(slot).isEmpty()) {
                    inventory.setStack(slot, original.copy());
                    changed = true;
                } else {
                    inventory.offerOrDrop(original.copy());
                    changed = true;
                }
            }
        }
        if (changed) {
            inventory.markDirty();
            player.playerScreenHandler.syncState();
        }
    }
}