package com.douluo.ui;

import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.entity.Entity;
import net.minecraft.entity.ItemEntity;
import net.minecraft.entity.passive.VillagerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Box;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * v1.3.4 卡顿兜底（v46 修订）：旧存档 NPC 重复叠加与自然掉落物堆积清理。
 *
 * 1) 旧版 load 时 world_npcs 在所有 NPC 坐标无条件召唤，远处区块未加载导致 unless entity 判定不到，
 *    每次启动/重载都会多生成一份，正式存档里 582 个村民（每个势力 NPC 叠了 40+ 个）导致圣魂村/城镇掉到几帧。
 *    每个村民实体进入世界时按 NPC 标签去重；另外每 5 秒在玩家周围 64 格做一次兜底去重（Java 端一次实体查询，
 *    取代原先数据包对 16 个 NPC 标签各跑 4 条命令 = 每名玩家每次 64 条选择器命令的开销）。
 * 2) 树叶自然衰减在未加载区块保存了 4800+ 树苗/树枝/种子/苹果等掉落物；这类无自定义 NBT 的自然杂物
 *    在区块加载瞬间直接丢弃；每 5 秒在玩家周围 64 格再做一次兜底清理（取代数据包 cleanup_junk 里
 *    13 次全主世界 nbt={} 物品选择器 + data get 的高开销扫描）。
 */
public final class LagGuardManager {
    private static final Set<String> NATURAL_JUNK = Set.of(
            "minecraft:oak_sapling", "minecraft:spruce_sapling", "minecraft:birch_sapling",
            "minecraft:jungle_sapling", "minecraft:acacia_sapling", "minecraft:dark_oak_sapling",
            "minecraft:cherry_sapling", "minecraft:mangrove_propagule", "minecraft:azalea",
            "minecraft:flowering_azalea", "twigs:twig", "minecraft:wheat_seeds", "minecraft:snowball",
            "minecraft:lily_pad", "minecraft:dandelion", "minecraft:poppy", "minecraft:apple",
            "minecraft:feather"
    );
    private static final Set<String> LONG_KEEP_JUNK = Set.of("minecraft:apple", "minecraft:feather");
    /** v47：已做过“进服全量已加载实体清扫”的玩家；每个玩家进服只扫一次，不增加日常 tick 开销。 */
    private static final Set<UUID> JOIN_SWEPT = new HashSet<>();

    private LagGuardManager() {
    }

    public static void init() {
        ServerEntityEvents.ENTITY_LOAD.register(LagGuardManager::onEntityLoad);
        ServerTickEvents.END_SERVER_TICK.register(LagGuardManager::onServerTick);
    }

    private static void onEntityLoad(Entity entity, ServerWorld world) {
        try {
            if (entity instanceof ItemEntity item) {
                if (isNaturalJunk(item)) {
                    item.discard();
                }
                return;
            }
            if (entity instanceof VillagerEntity villager) {
                String npc = npcTag(villager);
                if (npc == null) {
                    return;
                }
                List<VillagerEntity> others = world.getEntitiesByClass(VillagerEntity.class,
                        villager.getBoundingBox().expand(24.0),
                        other -> other != villager && !other.isRemoved() && npc.equals(npcTag(other)));
                if (!others.isEmpty()) {
                    villager.discard();
                }
            }
        } catch (Throwable ignored) {
        }
    }

    /** 每 5 秒一次的轻量兜底：玩家周围 64 格的自然杂物与重复势力 NPC；新玩家进服时额外清扫一次所有已加载实体。 */
    private static void onServerTick(MinecraftServer server) {
        try {
            if (server == null) {
                return;
            }
            // v47：进服一次性全量清扫（只扫一次，不增加日常 tick 开销）。
            // 旧存档里未被玩家走近过的区块仍可能存着 42 份叠在一起的势力 NPC 或成片树叶杂物；
            // 玩家一传送过去就会整批加载造成卡顿与内存暴涨，这里在进服瞬间把已加载世界里的
            // 无主自然杂物、同标签重复村民、失去载体的魂兽模型一次清掉（未加载区块由 ENTITY_LOAD 逐个兜底）。
            if (server.getTicks() % 20 == 0) {
                for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
                    if (player == null || player.isRemoved()) {
                        continue;
                    }
                    if (JOIN_SWEPT.add(player.getUuid())) {
                        try {
                            sweepLoadedWorld(player.getServerWorld());
                        } catch (Throwable ignored) {
                        }
                    }
                }
            }
            if (server.getTicks() % 100 != 0) {
                return;
            }
            Set<UUID> seenVillagers = new HashSet<>();
            for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
                if (player == null || player.isRemoved()) {
                    continue;
                }
                ServerWorld world = player.getServerWorld();
                if (world == null) {
                    continue;
                }
                Box box = player.getBoundingBox().expand(64.0, 32.0, 64.0);
                // 1) 自然杂物：树叶衰减持续产生，10 秒（苹果/羽毛 60 秒）后清理
                for (ItemEntity item : world.getEntitiesByClass(ItemEntity.class, box,
                        e -> e != null && !e.isRemoved() && e.isAlive())) {
                    try {
                        if (isNaturalJunk(item)) {
                            int minAge = LONG_KEEP_JUNK.contains(Registries.ITEM.getId(item.getStack().getItem()).toString())
                                    ? 1200 : 100;
                            if (item.age >= minAge) {
                                item.discard();
                            }
                        }
                    } catch (Throwable ignored) {
                    }
                }
                // 2) 同标签势力 NPC 只保留离玩家最近 1 个
                Map<String, VillagerEntity> keep = new HashMap<>();
                for (VillagerEntity villager : world.getEntitiesByClass(VillagerEntity.class, box,
                        v -> v != null && !v.isRemoved() && v.isAlive())) {
                    if (!seenVillagers.add(villager.getUuid())) {
                        continue;
                    }
                    String npc = npcTag(villager);
                    if (npc == null) {
                        continue;
                    }
                    double d = villager.squaredDistanceTo(player);
                    VillagerEntity old = keep.get(npc);
                    if (old == null) {
                        keep.put(npc, villager);
                    } else if (d < old.squaredDistanceTo(player)) {
                        old.discard();
                        keep.put(npc, villager);
                    } else {
                        villager.discard();
                    }
                }
            }
        } catch (Throwable ignored) {
        }
    }

    /** v47：进服时对当前世界所有已加载实体清扫一次（自然杂物、重复村民、孤儿魂兽模型）。 */
    private static void sweepLoadedWorld(ServerWorld world) {
        if (world == null) {
            return;
        }
        List<Entity> discard = new ArrayList<>();
        Map<String, VillagerEntity> keepVillagers = new HashMap<>();
        int checked = 0;
        for (Entity e : world.iterateEntities()) {
            try {
                if (e == null || e.isRemoved()) {
                    continue;
                }
                checked++;
                if (e instanceof ItemEntity item) {
                    if (isNaturalJunk(item)) {
                        String id = Registries.ITEM.getId(item.getStack().getItem()).toString();
                        int minAge = LONG_KEEP_JUNK.contains(id) ? 1200 : 100;
                        if (item.age >= minAge) {
                            discard.add(item);
                        }
                    }
                } else if (e instanceof VillagerEntity villager) {
                    String npc = npcTag(villager);
                    if (npc != null) {
                        VillagerEntity old = keepVillagers.get(npc);
                        if (old == null) {
                            keepVillagers.put(npc, villager);
                        } else {
                            discard.add(villager);
                        }
                    }
                } else if (e.getCommandTags().contains("dl_soulbeast_model")) {
                    Entity veh = e.getVehicle();
                    if (veh == null || veh.isRemoved() || !veh.isAlive()
                            || !veh.getCommandTags().contains("dl_soulbeast")) {
                        discard.add(e);
                    }
                }
            } catch (Throwable ignored) {
            }
        }
        for (Entity e : discard) {
            try {
                e.discard();
            } catch (Throwable ignored) {
            }
        }
        if (!discard.isEmpty()) {
            DouluoUiMod.LOGGER.info("[douluo-lag] join sweep world={} checked={} removed={}",
                    world.getRegistryKey().getValue(), checked, discard.size());
        }
    }

    /** 只处理世界自然产生的杂物：带自定义模型 / 名称 / 附魔等的物品一律保留（金魂币等自定义雪球不会被误删）。 */
    private static boolean isNaturalJunk(ItemEntity item) {
        try {
            ItemStack stack = item.getStack();
            if (stack == null || stack.isEmpty() || stack.hasCustomName()) {
                return false;
            }
            NbtCompound nbt = stack.getNbt();
            if (nbt != null && (nbt.contains("CustomModelData") || nbt.contains("display")
                    || nbt.contains("Enchantments") || nbt.contains("AttributeModifiers")
                    || nbt.contains("BlockEntityTag"))) {
                return false;
            }
            String id = Registries.ITEM.getId(stack.getItem()).toString();
            if (!NATURAL_JUNK.contains(id)) {
                return false;
            }
            // v47 性能：先做便宜的物品 id/NBT 判断，只有确认是自然杂物候选时才序列化实体 NBT 检查 Owner/Thrower，
            // 避免区块加载时给每个魂环/金魂币/玩家物品都 new 一个 NbtCompound。
            NbtCompound entityNbt = item.writeNbt(new NbtCompound());
            if (entityNbt != null && (entityNbt.contains("Owner") || entityNbt.contains("Thrower"))) {
                return false;
            }
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    private static String npcTag(VillagerEntity villager) {
        String best = null;
        try {
            for (String tag : villager.getCommandTags()) {
                if (tag != null && tag.startsWith("dl_npc")) {
                    if (tag.equals("dl_npc")) {
                        continue;
                    }
                    if (best == null || tag.compareTo(best) < 0) {
                        best = tag;
                    }
                }
            }
        } catch (Throwable ignored) {
        }
        return best;
    }
}