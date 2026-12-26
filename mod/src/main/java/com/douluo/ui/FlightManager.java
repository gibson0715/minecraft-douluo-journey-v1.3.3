package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.Identifier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * V1.4.0 御气飞行：服务端只负责把「谁正在御气飞行 / 当前武魂 / 水平速度」同步给周围玩家，
 * 移动手感由 PlayerEntity.travel 尾部的御气加速实现，姿态与尾迹由客户端 FlightStage 绘制。
 */
public final class FlightManager {
    public static final Identifier STATE = new Identifier("douluoui", "flight_state");
    private static final Map<UUID, Integer> LAST = new HashMap<>();

    private FlightManager() {}

    public static void tick(MinecraftServer server) {
        if (server == null) return;
        int ticks = server.getTicks();
        var sb = server.getScoreboard();
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            int power = GrowthManager.readScore(sb, p, "dl_power");
            int awakened = GrowthManager.readScore(sb, p, "dl_awakened");
            int wid = Math.max(0, Math.min(16, GrowthManager.readScore(sb, p, "dl_wuhun")));
            boolean flying = p.getAbilities().flying && !p.isCreative() && !p.isSpectator()
                    && !p.hasVehicle() && !p.isFallFlying() && awakened == 1 && power >= 40;
            Integer prev = LAST.get(p.getUuid());
            boolean changed = flying ? (prev == null || prev != wid) : (prev != null);
            boolean periodic = flying && ticks % 8 == 0;
            if (changed || periodic) {
                if (flying) LAST.put(p.getUuid(), wid);
                else LAST.remove(p.getUuid());
                float speed = (float) Math.hypot(p.getVelocity().x, p.getVelocity().z);
                for (ServerPlayerEntity viewer : p.getServerWorld().getPlayers()) {
                    if (viewer != p && viewer.squaredDistanceTo(p) > 128 * 128) continue;
                    PacketByteBuf buf = PacketByteBufs.create();
                    buf.writeVarInt(p.getId());
                    buf.writeUuid(p.getUuid());
                    buf.writeVarInt(wid);
                    buf.writeBoolean(flying);
                    buf.writeFloat(speed);
                    ServerPlayNetworking.send(viewer, STATE, buf);
                }
            }
        }
        if (ticks % 200 == 0) {
            LAST.keySet().removeIf(uuid -> server.getPlayerManager().getPlayer(uuid) == null);
        }
    }

    public static void clear() {
        LAST.clear();
    }
}