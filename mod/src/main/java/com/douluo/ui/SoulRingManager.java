package com.douluo.ui;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.util.math.MathHelper;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * v21 魂环常驻外观：开启武魂（tag dl_wuhun_on）后，按已吸收的魂环数量与年限，
 * 在玩家「头顶冒出 → 自上而下依次降下 → 最终落到脚底平铺并绕脚旋转」一圈圈 3D 魂环（CMD 4801..4805 → soulring_1..5）。
 *   soulring_1 十年·白 / 2 百年·黄 / 3 千年·紫 / 4 万年·黑 / 5 十万年·红
 * v26 多环同心铺开：第一魂环在最内圈，越后吸收的魂环越靠外；相邻两圈之间保留固定净间距（RING_GAP 格），
 * 环带半径按「上一环外缘 + 间距 = 下一环内缘」递推（几何级增长），不再像以前那样几乎完全叠在一起。
 * 贴图与模型由 scripts/gen_soul_rings.py 生成（扁平圆环 + 锯齿焰须 + 放射长光芒）。
 * 纯服务端驱动 item_display，多人联机所有客户端可见；关闭武魂 / 死亡 / 离线 / 换维度自动回收。
 * 注意：标签用独立的 dl_soul_ring，绝不能带 SkillFxManager.FX_TAG，否则会被孤儿清扫误杀。
 */
public final class SoulRingManager {
    public static final String TAG = "dl_soul_ring";
    private static final int BASE_CMD = 4801; // 4801..4805 -> 十年/百年/千年/万年/十万年
    /** 魂环模型环带内缘 / 外缘占半平面宽（0.5 格 × scale）的比例：内缘半径 = 0.278 × scale，外缘 = 0.323 × scale。 */
    private static final float R_IN_FRAC = 0.278f;
    private static final float R_OUT_FRAC = 0.323f;
    /** v26 第一魂环（槽位 0）的环带内缘半径（格）。 */
    private static final float FIRST_INNER_RADIUS = 0.52f;
    /** v26 相邻两圈魂环之间的净间距（格）——保证每一圈魂环都清晰分离、互不重叠。 */
    private static final float RING_GAP = 0.16f;
    private static final float VIEW_RANGE = 32.0f;
    /** 静止时魂环贴地高度（第一圈）/ 每圈递增的极小高度差（避免 z-fighting）。 */
    private static final double REST_Y = 0.045;
    private static final double REST_STEP_Y = 0.026;
    /** 显形动画：从头顶冒出 → 自上而下落到脚底。每圈下落所需 tick、逐圈延迟、头顶起始高度、起始缩放。 */
    private static final int RISE_TICKS = 22;
    private static final int RISE_STAGGER = 3;
    private static final double HEAD_ABOVE = 0.38;
    private static final float START_SCALE = 0.18f;
    /** 落地后绕脚旋转角速度（度/游戏刻）。 */
    private static final float SPIN_SPEED = 1.5f;

    private static final class PlayerRings {
        final List<DisplayEntity.ItemDisplayEntity> ents = new ArrayList<>();
        ServerWorld world;
        int sig = -1;
        /** 本套魂环生成的服务器 tick（用于计算从头顶落下的显形动画）。 */
        int bornAt;
    }

    private static final Map<UUID, PlayerRings> ACTIVE = new HashMap<>();

    private SoulRingManager() {
    }

    /**
     * v26 第 slot 圈（0 = 第一魂环，最内圈）的 display 缩放：
     * 第一环内缘半径 FIRST_INNER_RADIUS，之后每一环的内缘 = 上一环外缘 + RING_GAP，
     * 于是各环半径依次递增、两两之间留出固定净间距（9 环时最外环带外缘约 4.7 格）。
     */
    private static float slotScale(int slot) {
        float inner = FIRST_INNER_RADIUS;
        for (int i = 0; i < slot; i++) {
            float outer = inner * (R_OUT_FRAC / R_IN_FRAC);
            inner = outer + RING_GAP;
        }
        return inner / R_IN_FRAC;
    }

    public static void tick(MinecraftServer server) {
        Scoreboard sb = server.getScoreboard();
        int t = server.getTicks();
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            boolean on = p.getCommandTags().contains("dl_wuhun_on") && !p.isSpectator() && p.isAlive();
            int baseRings = on ? MathHelper.clamp(GrowthManager.readScore(sb, p, "dl_rings"), 0, 9) : 0;
            boolean godRing = on && baseRings >= 9 && GrowthManager.readScore(sb, p, "dl_god_done") >= 1;
            int n = baseRings + (godRing ? 1 : 0);
            if (n <= 0) {
                clear(p.getUuid());
                continue;
            }
            int[] tiers = new int[n];
            int sig = n;
            for (int i = 0; i < n; i++) {
                int tier = (godRing && i == n - 1)
                        ? 6
                        : MathHelper.clamp(GrowthManager.readScore(sb, p, "dl_ring" + (i + 1)), 1, 5);
                tiers[i] = tier;
                sig = sig * 31 + tier;
            }
            boolean needRebuild = !(p.getWorld() instanceof ServerWorld);
            if (needRebuild) {
                clear(p.getUuid());
                continue;
            }
            ServerWorld world = (ServerWorld) p.getWorld();
            PlayerRings pr = ACTIVE.get(p.getUuid());
            boolean rebuild = pr == null || pr.sig != sig || pr.world != world || pr.ents.size() != n;
            if (!rebuild) {
                for (DisplayEntity.ItemDisplayEntity e : pr.ents) {
                    if (e == null || e.isRemoved()) {
                        rebuild = true;
                        break;
                    }
                }
            }
            if (rebuild) {
                if (pr != null) {
                    discard(pr);
                }
                pr = new PlayerRings();
                pr.sig = sig;
                pr.world = world;
                pr.bornAt = t;
                ACTIVE.put(p.getUuid(), pr);
                double headY = p.getY() + p.getHeight() + HEAD_ABOVE;
                for (int i = 0; i < n; i++) {
                    float baseScale = slotScale(i);
                    int cmd = BASE_CMD + tiers[i] - 1;
                    // 刚生成时：一小圈光环从头顶冒出（后续 tick 由下面的显形动画把它放大并送到脚底）
                    pr.ents.add(spawn(world, cmd, p.getX(), headY, p.getZ(), baseScale * START_SCALE, i));
                }
            }
            // 显形 + 常驻动画：
            //   显形：每圈依次在头顶以 START_SCALE 的小光环出现 → 22 tick 内 smoothstep 放大并自上而下降落
            //         → 最终落在脚底（REST_Y 贴地），落地瞬间有一圈轻微的回弹扩散。
            //   常驻：全部魂环平铺在脚底同心旋转（绕脚转），带极轻微呼吸与浮动。
            double headY = p.getY() + p.getHeight() + HEAD_ABOVE;
            for (int i = 0; i < n; i++) {
                DisplayEntity.ItemDisplayEntity e = pr.ents.get(i);
                int tier = tiers[i];
                float baseScale = slotScale(i);
                long age = t - pr.bornAt - (long) i * RISE_STAGGER;
                float raw = MathHelper.clamp(age / (float) RISE_TICKS, 0.0f, 1.0f);
                float ease = raw * raw * (3.0f - 2.0f * raw); // smoothstep：慢起 → 加速下落 → 缓停入位
                double restY = p.getY() + REST_Y + i * REST_STEP_Y;
                double y = headY + (restY - headY) * ease;
                y += 0.012 * MathHelper.sin(t * 0.06f + i * 0.9f) * ease; // 落地后的轻微上下浮动
                float grow = START_SCALE + (1.0f - START_SCALE) * ease;
                float breathe = 1.0f + 0.030f * MathHelper.sin(t * 0.07f + i * 1.3f) * ease;
                float scale = baseScale * grow * breathe;
                if (age > RISE_TICKS) {
                    // 落地回弹：一次轻微的放大-收回涟漪
                    int since = (int) (age - RISE_TICKS);
                    scale *= 1.0f + 0.085f * (float) Math.exp(-since / 5.5) * (float) Math.sin(since * 0.85f);
                }
                double ox = 0.020 * MathHelper.sin(t * 0.050f + i * 0.7f) * ease;
                double oz = 0.020 * MathHelper.cos(t * 0.045f + i * 1.1f) * ease;
                float yaw = (t * SPIN_SPEED + i * 37.0f) % 360.0f;
                SkillFxManager.applyDisplayEx(e, p.getX() + ox, y, p.getZ() + oz,
                        scale, scale, scale, yaw, 0.0f, false, VIEW_RANGE);
            }
        }
        // 离线玩家残留回收
        Iterator<Map.Entry<UUID, PlayerRings>> it = ACTIVE.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, PlayerRings> en = it.next();
            if (server.getPlayerManager().getPlayer(en.getKey()) == null) {
                discard(en.getValue());
                it.remove();
            }
        }
        // 兜底：每 100 tick 清一次「没人认领」的 dl_soul_ring（崩服 / 重载残留），只扫在线玩家周围 48 格盒子
        if (t % 100 == 0) {
            Set<UUID> live = new HashSet<>();
            for (PlayerRings pr : ACTIVE.values()) {
                for (DisplayEntity.ItemDisplayEntity e : pr.ents) {
                    if (e != null) {
                        live.add(e.getUuid());
                    }
                }
            }
            for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
                if (!(pl.getWorld() instanceof ServerWorld world)) {
                    continue;
                }
                try {
                    List<DisplayEntity.ItemDisplayEntity> list = world.getEntitiesByClass(
                            DisplayEntity.ItemDisplayEntity.class,
                            pl.getBoundingBox().expand(48.0, 24.0, 48.0),
                            e -> e.getCommandTags().contains(TAG));
                    for (DisplayEntity.ItemDisplayEntity e : list) {
                        if (!live.contains(e.getUuid())) {
                            e.discard();
                        }
                    }
                } catch (Exception ignored) {
                }
            }
        }
    }

    private static DisplayEntity.ItemDisplayEntity spawn(ServerWorld world, int cmd, double x, double y, double z,
                                                          float scale, int slot) {
        DisplayEntity.ItemDisplayEntity d = new DisplayEntity.ItemDisplayEntity(EntityType.ITEM_DISPLAY, world);
        d.setPosition(x, y, z);
        ItemStack stack = new ItemStack(Items.AMETHYST_SHARD);
        stack.getOrCreateNbt().putInt("CustomModelData", cmd);
        d.getStackReference(0).set(stack);
        d.addCommandTag(TAG);
        d.addCommandTag("dl_soul_ring_slot_" + (slot + 1));
        SkillFxManager.applyDisplayEx(d, x, y, z, scale, scale, scale, 0.0f, 0.0f, false, VIEW_RANGE);
        world.spawnEntity(d);
        return d;
    }

    private static void discard(PlayerRings pr) {
        for (DisplayEntity.ItemDisplayEntity e : pr.ents) {
            try {
                if (e != null && !e.isRemoved()) {
                    e.discard();
                }
            } catch (Exception ignored) {
            }
        }
        pr.ents.clear();
    }

    /** 关闭武魂 / 死亡 / 离线时调用：立刻收回该玩家的魂环。 */
    public static void clear(UUID uuid) {
        PlayerRings pr = ACTIVE.remove(uuid);
        if (pr != null) {
            discard(pr);
        }
    }

    /** 停服 / 重载时把全部魂环实体从世界移除，避免存档里堆积 item_display。 */
    public static void clearAll(MinecraftServer server) {
        for (PlayerRings pr : ACTIVE.values()) {
            discard(pr);
        }
        ACTIVE.clear();
        // 兜底：玩家周围 48 格内残留的 dl_soul_ring 也一并清掉
        for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
            if (!(pl.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            try {
                for (DisplayEntity.ItemDisplayEntity e : world.getEntitiesByClass(
                        DisplayEntity.ItemDisplayEntity.class,
                        pl.getBoundingBox().expand(48.0, 24.0, 48.0),
                        e -> e.getCommandTags().contains(TAG))) {
                    e.discard();
                }
            } catch (Exception ignored) {
            }
        }
    }
}