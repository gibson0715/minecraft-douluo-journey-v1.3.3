package com.douluo.ui.client;

import com.douluo.ui.FlightManager;
import com.douluo.ui.SpiritStyle;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.util.math.Vec3d;
import org.joml.Vector3f;

import java.util.*;

/**
 * V1.4.0 御气飞行客户端：接收服务端同步的飞行状态，驱动骨架滑翔姿态与风/灵气尾迹粒子。
 * 纯客户端表现，不参与碰撞与伤害判定；关闭粒子/低粒子设置时自动减半。
 */
final class FlightStage {
    private record State(int wid, int until, float speed) {}
    private static final Map<Integer, State> STATES = new HashMap<>();

    private FlightStage() {}

    static void init() {
        ClientPlayNetworking.registerGlobalReceiver(FlightManager.STATE, (c, h, b, r) -> {
            int id = b.readVarInt();
            UUID uuid = b.readUuid();
            int wid = Math.max(0, Math.min(16, b.readVarInt()));
            boolean on = b.readBoolean();
            float speed = b.readFloat();
            c.execute(() -> {
                if (c.world == null) return;
                if (!(c.world.getEntityById(id) instanceof AbstractClientPlayerEntity p) || !p.getUuid().equals(uuid)) return;
                if (!on) {
                    STATES.remove(id);
                    return;
                }
                STATES.put(id, new State(wid, SceneDirector.time() + 48, Float.isFinite(speed) ? Math.max(0f, speed) : 0f));
                PlayerStage.ensureFlight(p);
            });
        });
    }

    static boolean flying(AbstractClientPlayerEntity p) {
        State s = STATES.get(p.getId());
        return s != null && SceneDirector.time() <= s.until;
    }

    static int wid(AbstractClientPlayerEntity p) {
        State s = STATES.get(p.getId());
        return s == null ? 0 : s.wid();
    }

    static float speed(AbstractClientPlayerEntity p) {
        State s = STATES.get(p.getId());
        return s == null ? 0f : s.speed();
    }

    static void clear() {
        STATES.clear();
    }

    static void tick(MinecraftClient mc) {
        int now = SceneDirector.time();
        STATES.entrySet().removeIf(e -> now > e.getValue().until());
        if (mc.world == null || mc.player == null || STATES.isEmpty() || !SceneOptions.current.skeleton) return;
        ClientWorld world = mc.world;
        int density = Math.max(1, SceneOptions.current.quality + 1);
        long worldTime = world.getTime();
        int budget = 0;
        for (Map.Entry<Integer, State> entry : STATES.entrySet()) {
            if (++budget > 8) break;
            if (!(world.getEntityById(entry.getKey()) instanceof AbstractClientPlayerEntity p)) continue;
            if (!p.isAlive() || p.isInvisible() || p.isSpectator()) continue;
            if (mc.player.squaredDistanceTo(p) > 72 * 72) continue;
            int wid = entry.getValue().wid();
            int accent = wid >= 1 && wid <= 16 ? SpiritStyle.of(wid).accent() : 0xA8E8FF;
            float r = ((accent >> 16) & 255) / 255f;
            float g = ((accent >> 8) & 255) / 255f;
            float b = (accent & 255) / 255f;

            Vec3d pos = p.getLerpedPos(1f);
            Vec3d vel = p.getVelocity();
            double hs = Math.hypot(vel.x, vel.z);
            double total = hs + Math.abs(vel.y) * 0.6;
            Vec3d mid = pos.add(0, p.getHeight() * 0.56, 0);

            if (total > 0.12) {
                Vec3d back = vel.lengthSquared() > 1.0E-5 ? vel.normalize().multiply(-0.42) : Vec3d.ZERO;
                Vec3d perp = hs > 0.01 ? new Vec3d(-vel.z / hs, 0, vel.x / hs) : Vec3d.ZERO;
                int streams = density >= 2 ? 2 : 1;
                for (int k = 0; k < streams; k++) {
                    double side = streams == 1 ? 0 : (k == 0 ? -0.24 : 0.24);
                    // 风带：角色两侧向后拖出武魂本色的灵气尘与白色风痕
                    Vec3d at = mid.add(perp.multiply(side)).add(back);
                    double jitter = (worldTime * 0.137 + p.getId() * 0.31 + k * 0.57) % 1.0 - 0.5;
                    world.addParticle(new DustParticleEffect(new Vector3f(r, g, b), 1.15f + (float) Math.min(0.75, total * 0.32)),
                            at.x, at.y + (k == 0 ? 0.14 : -0.16), at.z,
                            -vel.x * 0.16 + jitter * 0.035, -vel.y * 0.07 + 0.018, -vel.z * 0.16 - jitter * 0.035);
                }
                if (density >= 2 && (worldTime + p.getId()) % 2 == 0) {
                    world.addParticle(ParticleTypes.END_ROD, mid.x - vel.x * 0.34, mid.y - 0.34, mid.z - vel.z * 0.30,
                            -vel.x * 0.09, -0.01, -vel.z * 0.09);
                }
                if (density >= 3 && (worldTime + p.getId()) % 3 == 0) {
                    world.addParticle(ParticleTypes.CLOUD, mid.x - vel.x * 0.46, mid.y - 0.44, mid.z - vel.z * 0.42,
                            -vel.x * 0.05, -0.02, -vel.z * 0.05);
                }
            } else {
                // 悬停御气：脚边环绕一圈缓慢旋转的灵气尘
                double ang = worldTime * 0.16 + p.getId() * 0.77;
                double rx = Math.cos(ang) * 0.58, rz = Math.sin(ang) * 0.58;
                world.addParticle(new DustParticleEffect(new Vector3f(r, g, b), 0.95f),
                        pos.x + rx, pos.y + 0.85 + Math.sin(worldTime * 0.12 + p.getId()) * 0.12, pos.z + rz,
                        -rx * 0.045, 0.02, -rz * 0.045);
                if (density >= 2 && (worldTime + p.getId()) % 4 == 0) {
                    world.addParticle(ParticleTypes.END_ROD, pos.x + rx * 0.7, pos.y + 0.12, pos.z + rz * 0.7, 0, 0.012, 0);
                }
            }
        }
    }
}