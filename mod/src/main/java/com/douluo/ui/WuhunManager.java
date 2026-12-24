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
 */
public final class WuhunManager {
    private static final Map<UUID, Map<Integer, ItemStack>> SAVED = new HashMap<>();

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
        return nbt != null && nbt.contains("dl_wuhun_weapon");
    }

    private static int weaponId(ItemStack stack) {
        if (!isWuhunWeapon(stack)) return 0;
        NbtCompound nbt = stack.getNbt();
        return nbt == null ? 0 : nbt.getInt("dl_wuhun_weapon");
    }

    private static int taggedWeaponId(ServerPlayerEntity player) {
        for (int i = 1; i <= 16; i++) {
            if (player.getCommandTags().contains("dl_weapon_w" + i)) {
                return i;
            }
        }
        return 0;
    }

    private static ItemStack createWeapon(int wid) {
        ItemStack stack = new ItemStack(Items.SNOWBALL);
        NbtCompound nbt = stack.getOrCreateNbt();
        nbt.putInt("CustomModelData", 1000 + wid);
        nbt.putInt("dl_wuhun_weapon", wid);
        String name = (wid >= 1 && wid < WEAPON_NAMES.length && !WEAPON_NAMES[wid].isEmpty())
                ? WEAPON_NAMES[wid] : "器武魂";
        stack.setCustomName(Text.literal("◈ " + name).formatted(Formatting.GOLD, Formatting.BOLD));
        return stack;
    }

    public static void tick(MinecraftServer server) {
        boolean sweep = server.getTicks() % 20 == 0;
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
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

        // 切槽位时：把其他槽位的武魂武器立刻归还为原物品，保证背包里永远只有主手这一把临时武器
        for (int slot = 0; slot < inventory.size(); slot++) {
            if (slot == selected) continue;
            ItemStack stack = inventory.getStack(slot);
            if (isWuhunWeapon(stack)) {
                ItemStack original = saved.remove(slot);
                inventory.setStack(slot, original != null ? original : ItemStack.EMPTY);
            }
        }

        if (isWuhunWeapon(hand) && weaponId(hand) == wid) {
            return;
        }
        if (!isWuhunWeapon(hand)) {
            // 按槽位保存原物品；若同一槽位此前已保存过（如死亡后背包清空）则保留原记录
            saved.putIfAbsent(selected, hand.copy());
        }
        ItemStack weapon = createWeapon(wid);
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
        if (saved != null) {
            // 第一轮：把还在槽位里的武魂武器换回原物品
            for (Map.Entry<Integer, ItemStack> entry : saved.entrySet()) {
                int slot = entry.getKey();
                if (slot >= 0 && slot < inventory.size() && isWuhunWeapon(inventory.getStack(slot))) {
                    inventory.setStack(slot, entry.getValue());
                    changed = true;
                    entry.setValue(ItemStack.EMPTY);
                }
            }
            // 第二轮：若武器因死亡等原因已从槽位消失且槽位为空（如重生后），把原物品补回，绝不吞物品
            for (Map.Entry<Integer, ItemStack> entry : saved.entrySet()) {
                int slot = entry.getKey();
                ItemStack original = entry.getValue();
                if (original == null || original.isEmpty()) continue;
                if (slot >= 0 && slot < inventory.size() && inventory.getStack(slot).isEmpty()) {
                    inventory.setStack(slot, original.copy());
                    changed = true;
                } else if (slot < 0 || slot >= inventory.size()) {
                    inventory.offerOrDrop(original.copy());
                    changed = true;
                }
            }
        }
        for (int slot = 0; slot < inventory.size(); slot++) {
            if (isWuhunWeapon(inventory.getStack(slot))) {
                inventory.setStack(slot, ItemStack.EMPTY);
                changed = true;
            }
        }
        if (changed) {
            inventory.markDirty();
            player.playerScreenHandler.syncState();
        }
    }

    private static boolean hasAnyWeapon(net.minecraft.entity.player.PlayerInventory inventory) {
        for (int slot = 0; slot < inventory.size(); slot++) {
            if (isWuhunWeapon(inventory.getStack(slot))) return true;
        }
        return false;
    }
}