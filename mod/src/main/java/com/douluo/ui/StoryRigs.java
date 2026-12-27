package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.MarkerEntity;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Box;

import java.util.ArrayList;
import java.util.List;

/** V1.4.2: sync overworld story-boss markers so the client renders the new skeletal rigs instead of old item_display models. */
public final class StoryRigs {
    public static final String[] KEYS = {
            "bi_dong", "tang_san", "tang_hao", "bo_sai_xi", "hu_lie_na", "xie_yue", "yan",
            "gu_rong", "tang_chen", "titan_ape", "azure_bull_python", "ice_scorpion", "deep_sea_whale"
    };
    private StoryRigs() {}

    private static String suffixOf(MarkerEntity marker) {
        var tags = marker.getCommandTags();
        if (!tags.contains("dl_story_npc")) return null;
        for (String key : KEYS) if (tags.contains("dl_story_" + key)) return key;
        return null;
    }

    public static void tick(MinecraftServer server) {
        if (server.getTicks() % 20 != 0) return;
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            if (!ServerPlayNetworking.canSend(player, CombatEvents.STORY)) continue;
            ServerWorld world = player.getServerWorld();
            Box area = player.getBoundingBox().expand(100, 64, 100);
            List<MarkerEntity> near = world.getEntitiesByType(EntityType.MARKER, area,
                    m -> suffixOf(m) != null && player.squaredDistanceTo(m) < 100 * 100);
            if (near.isEmpty()) {
                PacketByteBuf empty = PacketByteBufs.create();
                empty.writeVarInt(0);
                ServerPlayNetworking.send(player, CombatEvents.STORY, empty);
                continue;
            }
            List<String> keys = new ArrayList<>(near.size());
            List<MarkerEntity> valid = new ArrayList<>(near.size());
            for (MarkerEntity m : near) {
                String key = suffixOf(m);
                if (key != null) { keys.add(key); valid.add(m); }
            }
            PacketByteBuf buf = PacketByteBufs.create();
            buf.writeVarInt(valid.size());
            for (int i = 0; i < valid.size(); i++) {
                MarkerEntity m = valid.get(i);
                buf.writeString(keys.get(i), 32);
                buf.writeDouble(m.getX());
                buf.writeDouble(m.getY());
                buf.writeDouble(m.getZ());
            }
            ServerPlayNetworking.send(player, CombatEvents.STORY, buf);
        }
    }
}