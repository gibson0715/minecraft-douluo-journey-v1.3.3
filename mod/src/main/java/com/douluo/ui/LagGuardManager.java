package com.douluo.ui;

import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.entity.Entity;
import net.minecraft.entity.ItemEntity;
import net.minecraft.entity.passive.VillagerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.Registries;
import net.minecraft.server.world.ServerWorld;

import java.util.List;
import java.util.Set;

/**
 * v1.3.4 卡顿兜底：旧存档 NPC 重复叠加与自然掉落物堆积清理。
 *
 * 1) 旧版 load 时 world_npcs 在所有 NPC 坐标无条件召唤，远处区块未加载导致 unless entity 判定不到，
 *    每次启动/重载都会多生成一份，正式存档里 582 个村民（每个势力 NPC 叠了 40+ 个）导致圣魂村/城镇掉到几帧。
 *    现在每个村民实体进入世界时按 NPC 标签去重：同一标签 24 格内已有存活个体则直接丢弃新加载的那一个。
 * 2) 树叶自然衰减在未加载区块保存了 4800+ 树苗/树枝/种子/苹果等掉落物；现在这类无自定义 NBT 的自然杂物
 *    在区块加载瞬间直接丢弃，避免玩家走近时一次性渲染/结算上千个 ItemEntity。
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

    private LagGuardManager() {
    }

    public static void init() {
        ServerEntityEvents.ENTITY_LOAD.register(LagGuardManager::onEntityLoad);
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

    /** 只处理世界自然产生的杂物：带自定义模型 / 名称 / 附魔等的物品一律保留（金魂币等自定义雪球不会被误删）。 */
    private static boolean isNaturalJunk(ItemEntity item) {
        try {
            // 玩家主动丢弃（Q / 投掷器带 Owner/Thrower）的物品保留，只清世界自然衰减产生的无主杂物。
            NbtCompound entityNbt = item.writeNbt(new NbtCompound());
            if (entityNbt != null && (entityNbt.contains("Owner") || entityNbt.contains("Thrower"))) {
                return false;
            }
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
            return NATURAL_JUNK.contains(id);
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