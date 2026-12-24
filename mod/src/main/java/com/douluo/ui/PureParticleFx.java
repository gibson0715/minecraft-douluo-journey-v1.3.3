package com.douluo.ui;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;
import org.joml.Vector3f;

import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

/**
 * v1.3.3：ACT-03 纯粒子表（moves.json 的 emitter.tint / emitter.litePoints / geometry.length|halfWidth）
 * 数据驱动的无贴图尘粒层。与旧 item_display 特效并行，不参与伤害结算。
 * 为控帧，每招固定 5 个发射站、合计不超过 30 颗，按“高画质/均衡/流畅”的 lite 点数比例缩放。
 */
public final class PureParticleFx {
    private PureParticleFx() {}

    private static volatile Map<String, float[]> TABLE = null;

    private static void ensureLoaded() {
        if (TABLE != null) {
            return;
        }
        Map<String, float[]> map = new HashMap<>();
        try (InputStream in = PureParticleFx.class.getResourceAsStream("/assets/douluo/data/moves.json")) {
            if (in != null) {
                String txt = new String(in.readAllBytes(), StandardCharsets.UTF_8);
                JsonObject root = JsonParser.parseString(txt).getAsJsonObject();
                JsonArray weapons = root.getAsJsonArray("weapons");
                for (int wi = 0; wi < weapons.size(); wi++) {
                    JsonObject w = weapons.get(wi).getAsJsonObject();
                    JsonArray skills = w.getAsJsonArray("skills");
                    int wid = w.has("wid") ? w.get("wid").getAsInt() : (wi + 1);
                    for (int si = 0; si < skills.size(); si++) {
                        JsonObject s = skills.get(si).getAsJsonObject();
                        int slot = s.has("slot") ? s.get("slot").getAsInt() : (si + 1);
                        float r = 1f, g = 1f, b = 1f;
                        float count = 60f;
                        float len = 8f, half = 1.5f;
                        if (s.has("emitter") && s.get("emitter").isJsonObject()) {
                            JsonObject em = s.getAsJsonObject("emitter");
                            if (em.has("tint")) {
                                String hex = em.get("tint").getAsString().replace("#", "");
                                if (hex.length() >= 6) {
                                    r = Integer.parseInt(hex.substring(0, 2), 16) / 255f;
                                    g = Integer.parseInt(hex.substring(2, 4), 16) / 255f;
                                    b = Integer.parseInt(hex.substring(4, 6), 16) / 255f;
                                }
                            }
                            if (em.has("litePoints")) {
                                count = em.get("litePoints").getAsFloat();
                            }
                        }
                        if (s.has("geometry") && s.get("geometry").isJsonObject()) {
                            JsonObject geo = s.getAsJsonObject("geometry");
                            if (geo.has("length")) len = geo.get("length").getAsFloat();
                            if (geo.has("halfWidth")) half = geo.get("halfWidth").getAsFloat();
                        }
                        map.put(wid + "_" + slot, new float[]{r, g, b, count, Math.min(20f, Math.max(3f, len)),
                                Math.min(5f, Math.max(0.5f, half))});
                    }
                }
            }
        } catch (Throwable ignored) {
        }
        TABLE = map;
    }

    public static void emit(ServerPlayerEntity player, int wid, int slot) {
        ensureLoaded();
        Map<String, float[]> table = TABLE;
        if (table == null || table.isEmpty()) {
            return;
        }
        float[] d = table.get(wid + "_" + slot);
        if (d == null) {
            return;
        }
        if (!(player.getWorld() instanceof ServerWorld world)) {
            return;
        }
        int total = (int) Math.min(30f, Math.max(10f, d[3] * 0.08f));
        int stations = 5;
        int per = Math.max(1, total / stations);
        DustParticleEffect dust = new DustParticleEffect(new Vector3f(d[0], d[1], d[2]), 1.15f);
        Vec3d eye = player.getEyePos();
        double yaw = Math.toRadians(player.getYaw());
        double fx = -Math.sin(yaw), fz = Math.cos(yaw);
        float len = d[4];
        float half = d[5];
        for (int s = 1; s <= stations; s++) {
            double dist = len * s / (stations + 0.0) * 0.92;
            double cx = eye.x + fx * dist;
            double cz = eye.z + fz * dist;
            double cy = eye.y - 0.55;
            double spr = Math.max(0.25, half * 0.55);
            world.spawnParticles(dust, cx, cy, cz, per, spr, 0.55, spr, 0.005);
        }
    }
}