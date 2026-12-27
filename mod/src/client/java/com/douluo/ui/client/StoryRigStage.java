package com.douluo.ui.client;

import com.douluo.ui.BossBattle;
import com.douluo.ui.CombatEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.Vec3d;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** V1.4.2: draws the same skeletal rigs as arena bosses at story NPC locations, replacing legacy item_display models. */
final class StoryRigStage {
    private record Rig(String key, double x, double y, double z) {}
    private static volatile List<Rig> RIGS = List.of();
    private static final Set<String> KNOWN = Set.of(
            "bi_dong", "tang_san", "tang_hao", "bo_sai_xi", "hu_lie_na", "xie_yue", "yan",
            "gu_rong", "tang_chen", "titan_ape", "azure_bull_python", "ice_scorpion", "deep_sea_whale");
    private static final Set<String> PREFETCHED = new HashSet<>();
    private StoryRigStage() {}

    static void init() {
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.STORY, (mc, handler, buf, responseSender) -> {
            try {
                int n = buf.readVarInt();
                if (n < 0 || n > 64) return;
                List<Rig> parsed = new ArrayList<>(n);
                for (int i = 0; i < n; i++) {
                    String key = buf.readString(32);
                    double x = buf.readDouble(), y = buf.readDouble(), z = buf.readDouble();
                    if (KNOWN.contains(key)) parsed.add(new Rig(key, x, y, z));
                }
                List<Rig> snapshot = List.copyOf(parsed);
                mc.execute(() -> RIGS = snapshot);
            } catch (Throwable ignored) {}
        });
    }

    static void reset() {
        RIGS = List.of();
        PREFETCHED.clear();
    }

    static void tick(MinecraftClient mc) {
        List<Rig> rigs = RIGS;
        if (rigs.isEmpty() || mc.player == null) return;
        for (Rig r : rigs) {
            if (mc.player.squaredDistanceTo(r.x, r.y, r.z) > 110 * 110) continue;
            if (PREFETCHED.add(r.key)) MartialRig.prefetch(r.key);
        }
    }

    static void mesh(SceneFrame ctx) {
        List<Rig> rigs = RIGS;
        MinecraftClient mc = MinecraftClient.getInstance();
        if (rigs.isEmpty() || mc.player == null || !SceneOptions.current.models) return;
        float now = SceneDirector.time() + ctx.tickDelta();
        try (var m = new FacetBatch(ctx, false)) {
            for (Rig r : rigs) {
                if (mc.player.squaredDistanceTo(r.x, r.y, r.z) > 112 * 112) continue;
                MartialRig rig = MartialRig.model(r.key);
                if (rig == null) continue;
                // 按各 Boss 原名牌高度校准，避免新骨骼比旧展示模型高出一截后名牌卡进模型里。
                double scale = switch (r.key) {
                    case "titan_ape" -> 4.30;
                    case "azure_bull_python" -> 3.55;
                    case "ice_scorpion" -> 0.60;
                    case "deep_sea_whale" -> 0.48;
                    case "bi_dong" -> 0.65;
                    case "tang_san" -> 0.67;
                    case "tang_hao" -> 0.68;
                    case "bo_sai_xi" -> 0.61;
                    case "hu_lie_na" -> 0.59;
                    case "xie_yue" -> 0.76;
                    case "yan" -> 0.57;
                    case "gu_rong" -> 0.58;
                    case "tang_chen" -> 0.59;
                    default -> 0.72;
                };
                Vec3d anchor = new Vec3d(r.x, r.y, r.z);
                Vec3d facing = new Vec3d(mc.player.getX() - r.x, 0, mc.player.getZ() - r.z);
                if (facing.lengthSquared() < 1e-6) facing = new Vec3d(0, 0, 1);
                rig.draw(m, m.basis(anchor, facing, 1.0), BossBattle.IDLE, now, 1f, scale, 0f);
            }
        }
    }
}