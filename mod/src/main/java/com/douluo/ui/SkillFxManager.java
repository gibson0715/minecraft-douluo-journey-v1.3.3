package com.douluo.ui;

import net.minecraft.block.BlockState;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.decoration.ArmorStandEntity;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.passive.VillagerEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.projectile.ProjectileEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtFloat;
import net.minecraft.nbt.NbtList;
import net.minecraft.nbt.NbtString;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Hand;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * v11 魂技实体特效引擎（服务端驱动，多人联机所有客户端可见）。
 *
 * 所有特效均由 minecraft:item_display 渲染真实 3D 道具模型实现：
 *   CMD 5100 + 武魂编号*10 + 种类（1 剑气 2 光环 3 法阵 4 光束 5 魂力珠 6 雷霆 7 冲击）
 *   CMD 5300 + 武魂编号（兽武魂元素铠甲）
 *   CMD 1000 + 武魂编号（3D 武魂本体模型）
 *
 * 能力包括：弹道飞行/命中判定/拖尾、剑气轨迹、法阵与光环、光束、连锁雷霆、
 * 兽武魂附体全身铠甲、器武魂手持近战、七宝琉璃塔等前方悬浮、武魂真身巨型器灵。
 */
public final class SkillFxManager {
    public static final String FX_TAG = "dl_mod_fx";

    private static final int KIND_SLASH = 1;
    private static final int KIND_RING = 2;
    private static final int KIND_CIRCLE = 3;
    private static final int KIND_BEAM = 4;
    private static final int KIND_ORB = 5;
    private static final int KIND_BOLT = 6;
    private static final int KIND_IMPACT = 7;

    /** 器武魂：手持为近战武器 */
    private static final Set<Integer> WEAPON_IDS = Set.of(1, 5);
    /** 兽武魂：附体为元素铠甲 */
    private static final Set<Integer> ARMOR_IDS = Set.of(2, 3, 4, 6, 8, 9, 11, 12, 16);
    /** 辅助/植物/食物系：在身前悬浮 */
    private static final Set<Integer> FLOAT_IDS = Set.of(7, 10, 13, 14, 15);
    private static final int[] SKILL_CD = {0, 40, 80, 120, 200, 280, 340, 400, 480, 600, 800};

    private static final List<Fx> ACTIVE = new ArrayList<>();
    /** v1.3.3 优先修复 B：遍历 ACTIVE 期间新产生的拖尾/子特效先入队，遍历结束再合并，杜绝 ConcurrentModificationException。 */
    private static final List<Fx> PENDING = new ArrayList<>();
    private static final Map<UUID, PersistState> PERSIST = new HashMap<>();
    private static final Map<UUID, int[]> PREV_CD = new HashMap<>();
    private static final Set<UUID> ORPHAN_KEEP = new HashSet<>();

    private SkillFxManager() {
    }

    // ====================================================================== 对外入口

    public static void tick(MinecraftServer server) {
        // 每个 tick 轮询冷却跳变，避免漏掉魂技释放瞬间
        detectCasts(server);
        tickActive();
        tickPersistent(server);
        // v29：第 5~10 槽 96 个扩展魂技的专属 3D 精模演出
        UltSkillFxManager.tick(server);
        // v18 性能：每 20 tick 清扫一次“无主”残留特效（读档/崩服后 ACTIVE 已清空、实体却留在区块里的孤儿 dl_mod_fx）。
        // 只清理已加载区块内、且不在 ACTIVE 列表中的实体，绝不误伤正在播放的魂技特效。
        // v21 性能：孤儿清扫从每 20 tick 降为每 100 tick（5 秒）一次——残留只可能是读档/崩服遗留，无需高频扫描 96 格盒子
        if (server.getTicks() % 100 == 0) {
            sweepOrphans(server);
        }
    }

    private static void sweepOrphans(MinecraftServer server) {
        Set<UUID> live = new HashSet<>();
        for (Fx fx : ACTIVE) {
            if (fx.entity != null && !fx.entity.isRemoved()) {
                live.add(fx.entity.getUuid());
            }
        }
        // v19 性能：只扫“在线玩家周围 96 格盒子”内的 dl_mod_fx 孤儿（v18 每 20 tick 对 5 个世界做全量 ItemDisplay 扫描，同样拖慢主线程）
        for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
            if (!(pl.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            try {
                List<DisplayEntity.ItemDisplayEntity> list = world.getEntitiesByClass(
                        DisplayEntity.ItemDisplayEntity.class, pl.getBoundingBox().expand(96.0, 48.0, 96.0),
                        e -> e.getCommandTags().contains(FX_TAG));
                for (DisplayEntity.ItemDisplayEntity e : list) {
                    if (!live.contains(e.getUuid())) {
                        e.discard();
                    }
                }
            } catch (Exception ignored) {
            }
        }
    }

    public static void clearAll(MinecraftServer server) {
        ACTIVE.clear();
        PENDING.clear();
        PERSIST.clear();
        PREV_CD.clear();
        ORPHAN_KEEP.clear();
        UltSkillFxManager.clearAll(server);
        for (ServerWorld world : server.getWorlds()) {
            List<? extends Entity> list = world.getEntitiesByType(net.minecraft.entity.EntityType.ITEM_DISPLAY,
                    e -> e.getCommandTags().contains(FX_TAG));
            for (Entity e : list) {
                e.discard();
            }
        }
    }

    // ====================================================================== 施法检测

    private static void detectCasts(MinecraftServer server) {
        Scoreboard sb = server.getScoreboard();
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            int[] prev = PREV_CD.computeIfAbsent(player.getUuid(), k -> new int[11]);
            int awakened = GrowthManager.readScore(sb, player, "dl_awakened");
            int wid = GrowthManager.readScore(sb, player, "dl_wuhun");
            int rings = GrowthManager.readScore(sb, player, "dl_rings");
            for (int slot = 1; slot <= 10; slot++) {
                int cur = GrowthManager.readScore(sb, player, "dl_cd_skill" + slot);
                // v29：前 9 槽需环数 >= 槽位；第 10 槽为九环圆满后的神技（9 环即可解锁）
                int needRings = slot == 10 ? 9 : slot;
                if (cur > prev[slot] && cur >= SKILL_CD[slot] - 1 && awakened == 1
                        && wid >= 1 && wid <= 16 && rings >= needRings) {
                    try {
                        if (slot <= 4) {
                            castSkillFx(player, wid, slot);
                        } else {
                            UltSkillFxManager.castSkillFx(player, wid, slot);
                        }
                    } catch (Exception ignored) {
                    }
                    // v1.3.3：向附近客户端广播“已受理施法”，驱动动作与纯粒子（与旧特效并行，不改伤害）
                    try {
                        notifySkillCast(player, wid, slot);
                        PureParticleFx.emit(player, wid, slot);
                    } catch (Throwable ignored) {
                    }
                }
                prev[slot] = cur;
            }
        }
        // 清理离线玩家缓存
        PREV_CD.keySet().removeIf(id -> server.getPlayerManager().getPlayer(id) == null);
    }

    /** v1.3.3：把“已受理施法”广播给同维度 64 格内的客户端（动作播放由客户端消费同一事件编号）。 */
    private static void notifySkillCast(ServerPlayerEntity caster, int wid, int slot) {
        if (!(caster.getWorld() instanceof ServerWorld world)) {
            return;
        }
        for (ServerPlayerEntity p : world.getPlayers()) {
            if (p.squaredDistanceTo(caster) <= 64.0 * 64.0) {
                try {
                    PacketByteBuf buf = PacketByteBufs.create();
                    buf.writeVarInt(caster.getId());
                    buf.writeVarInt(wid);
                    buf.writeVarInt(slot);
                    ServerPlayNetworking.send(p, DouluoUiMod.CAST_CHANNEL, buf);
                } catch (Throwable ignored) {
                }
            }
        }
    }

    // ====================================================================== 近战命中特效（器武魂）

    public static void onMeleeHit(ServerPlayerEntity player, int wid, LivingEntity target) {
        if (!(player.getWorld() instanceof ServerWorld world)) {
            return;
        }
        Vec3d p = target.getPos().add(0, target.getHeight() * 0.62, 0);
        // 近战斩击面 + 冲击星芒（相机朝向）
        spawnStatic(world, wid, KIND_SLASH, p, 1.55f, 1.9f, player.getYaw(), 0, true, 8, 22f);
        spawnStatic(world, wid, KIND_IMPACT, p, 0.85f, 1.75f, 0, 0, true, 8, 0f);
        if (wid == 1) {
            // 昊天锤：锤面震荡环
            spawnStatic(world, wid, KIND_RING, new Vec3d(target.getX(), target.getY() + 0.12, target.getZ()),
                    1.2f, 2.8f, 0, 0, false, 12, 14f);
        } else {
            // 七杀剑：十字交叉剑气
            spawnStatic(world, wid, KIND_SLASH, p, 1.2f, 1.65f, player.getYaw() + 62f, 12f, true, 9, -18f);
        }
    }

    /** v12 器武魂重击命中：更大斩击面、多层震荡环与地面冲击波，实体感更强。 */
    public static void onMeleeHeavy(ServerPlayerEntity player, int wid, LivingEntity target, int power) {
        if (!(player.getWorld() instanceof ServerWorld world)) {
            return;
        }
        Vec3d p = target.getPos().add(0, target.getHeight() * 0.62, 0);
        float scale = 1.0f + Math.min(0.35f, Math.max(0, power) * 0.004f);
        // 主斩击面（两道十字交叉，跟随玩家朝向）
        spawnStatic(world, wid, KIND_SLASH, p, 2.35f * scale, 2.85f * scale, player.getYaw(), 0, true, 12, 34f);
        spawnStatic(world, wid, KIND_SLASH, p, 1.85f * scale, 2.35f * scale,
                player.getYaw() + 88f, 14f, true, 10, -28f);
        // 中心重击星芒 + 冲击球
        spawnStatic(world, wid, KIND_IMPACT, p, 1.25f * scale, 2.65f * scale, 0, 0, true, 10, 0f);
        // 地面冲击圈与扩散震荡环
        Vec3d ground = new Vec3d(target.getX(), findGroundY(world, target.getPos()) + 0.05, target.getZ());
        spawnStatic(world, wid, KIND_CIRCLE, ground, 2.6f * scale, 3.5f * scale, 0, 0, false, 16, 6f);
        spawnStatic(world, wid, KIND_RING, ground.add(0, 0.03, 0), 1.35f * scale, 3.7f * scale, 0, 0, false, 14, 18f);
        for (int i = 0; i < 3; i++) {
            spawnStatic(world, wid, KIND_RING, p.add(0, -0.35 + i * 0.45, 0),
                    (1.55f + i * 0.30f) * scale, 3.25f * scale, 0, 0, false, 12,
                    (i % 2 == 0 ? 1f : -1f) * 16f);
        }
        // 火星/魂力碎屑向四周迸发
        ambientBurst(world, wid, p, 0.9f, net.minecraft.particle.ParticleTypes.END_ROD);
        ambientBurst(world, wid, ground.add(0, 0.4, 0), 1.4f, net.minecraft.particle.ParticleTypes.CRIT);
    }

    // ====================================================================== 附体 / 悬浮 / 真身 持久视觉

    private static final class PersistState {
        int wid;
        boolean armorShown;
        boolean zhenShown;
        DisplayEntity.ItemDisplayEntity armor;
        DisplayEntity.ItemDisplayEntity phantom;
        DisplayEntity.ItemDisplayEntity floating;
        DisplayEntity.ItemDisplayEntity ring;
        DisplayEntity.ItemDisplayEntity circle;
        DisplayEntity.ItemDisplayEntity orb1;
        DisplayEntity.ItemDisplayEntity orb2;
        DisplayEntity.ItemDisplayEntity auraOrb;
    }

    private static void tickPersistent(MinecraftServer server) {
        Scoreboard sb = server.getScoreboard();
        Set<UUID> online = new HashSet<>();
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            online.add(player.getUuid());
            int awakened = GrowthManager.readScore(sb, player, "dl_awakened");
            int wid = GrowthManager.readScore(sb, player, "dl_wuhun");
            boolean possess = player.getCommandTags().contains("dl_possessing");
            boolean zhen = player.getCommandTags().contains("dl_zhenshining");
            PersistState ps = PERSIST.get(player.getUuid());
            if (awakened != 1 || wid < 1 || wid > 16 || (!possess && !zhen)) {
                if (ps != null) {
                    cleanupPersist(ps);
                    PERSIST.remove(player.getUuid());
                }
                continue;
            }
            if (ps == null || ps.wid != wid) {
                if (ps != null) {
                    cleanupPersist(ps);
                }
                ps = new PersistState();
                ps.wid = wid;
                PERSIST.put(player.getUuid(), ps);
            }
            if (!(player.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            updatePersist(world, player, ps, possess, zhen, server.getTicks());
        }
        // 离线/不在线玩家的残留清理
        Iterator<Map.Entry<UUID, PersistState>> it = PERSIST.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, PersistState> en = it.next();
            if (!online.contains(en.getKey())) {
                cleanupPersist(en.getValue());
                it.remove();
            }
        }
    }

    private static void cleanupPersist(PersistState ps) {
        discard(ps.armor);
        discard(ps.phantom);
        discard(ps.floating);
        discard(ps.ring);
        discard(ps.circle);
        discard(ps.orb1);
        discard(ps.orb2);
        discard(ps.auraOrb);
        ps.armor = ps.phantom = ps.floating = ps.ring = ps.circle = ps.orb1 = ps.orb2 = ps.auraOrb = null;
    }

    private static void discard(Entity e) {
        if (e != null && !e.isRemoved()) {
            e.discard();
        }
    }

    private static void updatePersist(ServerWorld world, ServerPlayerEntity player, PersistState ps,
                                      boolean possess, boolean zhen, long ticks) {
        int wid = ps.wid;
        boolean armorType = ARMOR_IDS.contains(wid);
        boolean floatType = FLOAT_IDS.contains(wid);
        boolean weaponType = WEAPON_IDS.contains(wid);

        Vec3d base = player.getPos();
        float yaw = player.getYaw();
        float pitch = player.getPitch();
        double phase = ticks * 0.12;

        // 兽武魂元素铠甲（附体或真身时都显示）
        if (armorType) {
            // 模型正面朝北（-Z），实体 yaw 需额外加 180° 才与玩家面朝方向一致（护额开口在正面）
            float armorYaw = yaw + 180f;
            if (ps.armor == null) {
                ps.armor = spawnDisplay(world, 5300 + wid, base.x, base.y + 0.5, base.z, 1.0f, armorYaw, 0f, false, 1.0f);
                applyDisplay(ps.armor, base.x, base.y + 0.5, base.z, 1.0f, armorYaw, 0f, false);
            }
            double yOff = player.isSneaking() ? 0.38 : 0.5;
            applyDisplay(ps.armor, base.x, base.y + yOff, base.z, 1.0f, armorYaw, 0f, false);
        }

        // 辅助/植物/食物系：身前悬浮武魂
        if (floatType) {
            Vec3d look = player.getRotationVec(1.0f);
            Vec3d right = new Vec3d(-look.z, 0, look.x).normalize();
            double bob = Math.sin(phase * 1.6) * 0.12;
            Vec3d fpos = player.getEyePos().add(look.multiply(1.75)).add(0, -0.25 + bob, 0);
            float scale = wid == 13 ? 1.15f : (wid == 10 || wid == 14 ? 1.0f : (wid == 15 ? 0.8f : 0.95f));
            float spin = yaw + 180f + (float) ((ticks * 1.8) % 360.0);
            if (ps.floating == null) {
                ps.floating = spawnDisplay(world, 1000 + wid, fpos.x, fpos.y, fpos.z, scale, spin, 0f, false, 1.0f);
            }
            applyDisplay(ps.floating, fpos.x, fpos.y, fpos.z, scale, spin, 0f, false);
            if (ps.orb1 == null) {
                ps.orb1 = spawnDisplay(world, fxCmd(wid, KIND_ORB), fpos.x, fpos.y, fpos.z, 0.32f, 0, 0, false, 0.7f);
            }
            double oa = ticks * 0.22;
            Vec3d op = fpos.add(Math.cos(oa) * 0.65, Math.sin(oa * 1.4) * 0.28, Math.sin(oa) * 0.65);
            applyDisplay(ps.orb1, op.x, op.y, op.z, 0.34f, (float) (ticks * 9), 0f, false);
        } else if (ps.floating != null) {
            discard(ps.floating);
            ps.floating = null;
            discard(ps.orb1);
            ps.orb1 = null;
        }

        // 真身：巨型武魂器灵 + 大型法阵
        if (zhen) {
            Vec3d look = player.getRotationVec(1.0f);
            Vec3d flatLook = new Vec3d(look.x, 0, look.z);
            if (flatLook.lengthSquared() < 1e-4) {
                flatLook = new Vec3d(0, 0, 1);
            }
            flatLook = flatLook.normalize();
            Vec3d back = base.subtract(flatLook.multiply(2.1)).add(0, 2.35 + Math.sin(phase) * 0.18, 0);
            float pScale = 2.15f;
            float pYaw = yaw + 180f + (float) ((ticks * 3.2) % 360.0);
            if (ps.phantom == null) {
                ps.phantom = spawnDisplay(world, 1000 + wid, back.x, back.y, back.z, pScale, pYaw, 0f, false, 1.0f);
            }
            applyDisplay(ps.phantom, back.x, back.y, back.z, pScale, pYaw, 0f, false);
            if (ps.circle == null) {
                ps.circle = spawnDisplay(world, fxCmd(wid, KIND_CIRCLE), base.x, base.y + 0.08, base.z, 5.0f, 0, 0, false, 1.0f);
            }
            float cShrink = 5.0f + (float) Math.sin(phase * 0.8) * 0.25f;
            applyDisplay(ps.circle, base.x, base.y + 0.08, base.z, cShrink, (float) ((ticks * 3.0) % 360.0), 0f, false);
            if (ps.orb2 == null) {
                ps.orb2 = spawnDisplay(world, fxCmd(wid, KIND_ORB), base.x, base.y + 1.2, base.z, 0.7f, 0, 0, false, 0.8f);
            }
            double oa = ticks * 0.16;
            applyDisplay(ps.orb2, base.x + Math.cos(oa) * 2.2, base.y + 1.35 + Math.sin(oa * 1.7) * 0.3,
                    base.z + Math.sin(oa) * 2.2, 0.62f, (float) (ticks * 7), 0f, false);
        } else {
            if (ps.phantom != null) {
                discard(ps.phantom);
                ps.phantom = null;
            }
            if (ps.circle != null) {
                discard(ps.circle);
                ps.circle = null;
            }
            if (ps.orb2 != null) {
                discard(ps.orb2);
                ps.orb2 = null;
            }
        }

        // 附体 / 真身 脚下光环与武器魂环绕特效
        if (ps.ring == null) {
            ps.ring = spawnDisplay(world, fxCmd(wid, KIND_RING), base.x, base.y + 0.12, base.z, 1.9f, 0, 0, false, 1.0f);
        }
        float ringScale = (float) (1.9 + Math.sin(phase * 1.4) * 0.16);
        applyDisplay(ps.ring, base.x, base.y + 0.12, base.z, ringScale, (float) ((ticks * 5.5) % 360.0), 0f, false);

        // 器武魂 / 兽武魂附体时肩侧环绕魂力珠，强调能量实体
        if (!floatType && ps.auraOrb == null) {
            ps.auraOrb = spawnDisplay(world, fxCmd(wid, KIND_ORB), base.x, base.y + 1.2, base.z, 0.34f, 0, 0, false, 0.7f);
        }
        if (!floatType) {
            double oa = ticks * 0.2 + (weaponType ? 0.8 : 0.0);
            double r = zhen ? 1.65 : 1.05;
            Vec3d op = base.add(Math.cos(oa) * r, 1.05 + Math.sin(oa * 1.8) * 0.28, Math.sin(oa) * r);
            applyDisplay(ps.auraOrb, op.x, op.y, op.z, zhen ? 0.46f : 0.32f, (float) (ticks * 10), 0f, false);
        } else if (ps.auraOrb != null) {
            discard(ps.auraOrb);
            ps.auraOrb = null;
        }
    }

    // ====================================================================== 魂技特效分发

    private static void castSkillFx(ServerPlayerEntity player, int wid, int slot) {
        if (!(player.getWorld() instanceof ServerWorld world)) {
            return;
        }
        Vec3d eye = player.getEyePos();
        Vec3d look = player.getRotationVec(1.0f);
        Vec3d ground = new Vec3d(player.getX(), player.getY() + 0.08, player.getZ());
        // 所有魂技释放瞬间：脚下法阵 + 向外扩散光环
        spawnStatic(world, wid, KIND_CIRCLE, ground, 2.3f, 3.0f, 0, 0, false, 26, 7f);
        spawnStatic(world, wid, KIND_RING, ground.add(0, 0.04, 0), 1.2f, 2.8f, 0, 0, false, 16, 12f);

        switch (wid) {
            case 1 -> castHammer(world, player, eye, look, ground, slot);
            case 2 -> castDragon(world, player, eye, look, ground, slot);
            case 3 -> castPhoenix(world, player, eye, look, ground, slot);
            case 4 -> castTiger(world, player, eye, look, ground, slot);
            case 5 -> castSword(world, player, eye, look, ground, slot);
            case 6 -> castAngel(world, player, eye, look, ground, slot);
            case 7 -> castBlueSilver(world, player, eye, look, ground, slot);
            case 8 -> castSnake(world, player, eye, look, ground, slot);
            case 9 -> castCat(world, player, eye, look, ground, slot);
            case 10 -> castChrysanthemum(world, player, eye, look, ground, slot);
            case 11 -> castSpider(world, player, eye, look, ground, slot);
            case 12 -> castGhost(world, player, eye, look, ground, slot);
            case 13 -> castPagoda(world, player, eye, look, ground, slot);
            case 14 -> castBegonia(world, player, eye, look, ground, slot);
            case 15 -> castSausage(world, player, eye, look, ground, slot);
            case 16 -> castRabbit(world, player, eye, look, ground, slot);
            default -> {
            }
        }
    }

    // ---- 1 昊天锤
    private static void castHammer(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                Vec3d end = launchProjectile(w, p, 1001, 1.55f, 1.55, 8f, 1.7f, 26, 0.015, true, 30f);
                addBurst(w, 1, end == null ? eye.add(look.multiply(7)) : end, 2.2f, 10);
            }
            case 2 -> {
                spawnStatic(w, 1, KIND_CIRCLE, ground, 2.8f, 3.3f, 0, 0, false, 40, 4f);
                orbit(w, p, 1, fxCmd(1, KIND_ORB), 3, 1.35, 1.1, 0.42f, 60, 0.17);
            }
            case 3 -> {
                for (int i = -1; i <= 1; i++) {
                    Vec3d dir = rotateYaw(look, i * 22f);
                    launchProjectileDir(w, p, 1001, dir, 1.25f, 1.9, 7f, 1.5f, 24, 0.0, true, 35f);
                }
                addBurst(w, 1, eye.add(look.multiply(4.5)), 2.6f, 9);
            }
            default -> {
                Vec3d front = eye.add(look.multiply(2.6)).add(0, 0.6, 0);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1001, front.x, front.y + 0.9, front.z,
                        2.7f, p.getYaw(), 20f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, front, 26, 2.7f, 2.7f, 0.6f, 0f, false, 1, 0f, 0f));
                Vec3d impactPos = new Vec3d(front.x, findGroundY(w, front), front.z);
                addBurst(w, 1, impactPos.add(0, 0.4, 0), 5.2f, 16);
                spawnStatic(w, 1, KIND_CIRCLE, impactPos, 4.2f, 6.5f, 0, 0, false, 34, 5f);
                sweepDamage(w, p, eye.add(look.multiply(3.5)), 5.0f, 15f, StatusEffects.SLOWNESS, 40, 1);
            }
        }
    }

    // ---- 2 蓝电霸王龙
    private static void castDragon(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                chainLightning(w, p, 3, 7f, 8f, 6);
                axeSlash(w, 2, eye.add(look.multiply(1.8)), p.getYaw(), 2.0f, 13);
            }
            case 2 -> {
                Vec3d a = eye.add(look.multiply(0.8));
                Vec3d b = eye.add(look.multiply(10.5));
                beam(w, 2, a, b, 0.75f, 12);
                boltOrbs(w, 2, a, b, 7);
                addBurst(w, 2, b, 2.8f, 12);
                lineDamage(w, p, a, b, 1.5f, 11f, StatusEffects.SLOWNESS, 30, 0);
            }
            case 3 -> {
                spawnStatic(w, 2, KIND_CIRCLE, ground, 3.8f, 5.2f, 0, 0, false, 36, 4f);
                spawnStatic(w, 2, KIND_RING, ground, 2.5f, 6.0f, 0, 0, false, 22, 16f);
                for (int i = 0; i < 4; i++) {
                    Vec3d side = rotateYaw(look, 90 * i);
                    Vec3d a = eye.add(side.multiply(1.2)).add(0, 3.0, 0);
                    Vec3d b = ground.add(side.multiply(2.6)).add(0, 0.3, 0);
                    boltOrbs(w, 2, a, b, 5);
                }
                sweepDamage(w, p, ground, 5.2f, 10f, StatusEffects.SLOWNESS, 50, 1);
            }
            default -> {
                Vec3d c = ground.add(look.x * 3.0, 2.1, look.z * 3.0);
                DisplayEntity.ItemDisplayEntity dragon = spawnDisplay(w, 1002, c.x, c.y, c.z,
                        2.55f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, dragon, FxType.HOVER, c, 34, 2.55f, 2.55f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 2, KIND_CIRCLE, ground, 4.5f, 6.5f, 0, 0, false, 44, 4f);
                chainLightning(w, p, 5, 9f, 14f, 8);
                addBurst(w, 2, ground.add(look.x * 3.5, 1.2, look.z * 3.5), 5.0f, 18);
                sweepDamage(w, p, ground.add(look.x * 2.5, 1, look.z * 2.5), 5.5f, 13f, StatusEffects.SLOWNESS, 60, 1);
            }
        }
    }

    // ---- 3 邪火凤凰
    private static void castPhoenix(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                Vec3d a = eye.add(look.multiply(0.7));
                Vec3d b = eye.add(look.multiply(11.5));
                beam(w, 3, a, b, 0.62f, 13);
                boltOrbs(w, 3, a, b, 8);
                addBurst(w, 3, b, 2.4f, 12);
                lineDamage(w, p, a, b, 1.4f, 8f, null, 0, 0);
                igniteNear(w, b, 2.5f, 4);
            }
            case 2 -> {
                Vec3d dir = look.add(0, 0.1, 0).normalize();
                Vec3d end = launchProjectileDir(w, p, 1003, dir, 1.25f, 1.75, 9f, 3.2f, 26, 0.0, true, 28f);
                addBurst(w, 3, end == null ? eye.add(look.multiply(6)) : end, 3.6f, 16);
                igniteNear(w, end == null ? eye.add(look.multiply(6)) : end, 3.6f, 5);
                fireParticles(w, end == null ? eye.add(look.multiply(6)) : end, 3.0f);
            }
            case 3 -> {
                orbit(w, p, 3, 1003, 2, 1.4, 1.6, 0.7f, 70, 0.14);
                spawnStatic(w, 3, KIND_CIRCLE, ground, 3.1f, 3.8f, 0, 0, false, 50, 4f);
                spawnStatic(w, 3, KIND_RING, ground, 1.8f, 4.4f, 0, 0, false, 24, 13f);
            }
            default -> {
                Vec3d c = ground.add(0, 2.5, 0);
                DisplayEntity.ItemDisplayEntity phoenix = spawnDisplay(w, 1003, c.x, c.y, c.z,
                        2.5f, p.getYaw() + 180f, -12f, false, 1.0f);
                queueAdd(new Fx(w, phoenix, FxType.HOVER, c.add(0, 0.6, 0), 36, 2.5f, 2.5f, 0.9f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 3, KIND_CIRCLE, ground, 4.6f, 6.4f, 0, 0, false, 46, 4f);
                for (int i = 0; i < 6; i++) {
                    Vec3d pos = ground.add(Math.cos(i * Math.PI / 3) * 3.8, 0.15, Math.sin(i * Math.PI / 3) * 3.8);
                    spawnStatic(w, 3, KIND_IMPACT, pos.add(0, 0.5, 0), 1.6f, 3.0f, 0, 0, true, 18, 0f);
                }
                addBurst(w, 3, ground.add(0, 1.0, 0), 5.5f, 18);
                sweepDamage(w, p, ground, 5.8f, 14f, null, 0, 5);
            }
        }
    }

    // ---- 4 白虎
    private static void castTiger(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                Vec3d a = eye.add(look.multiply(0.8));
                Vec3d b = eye.add(look.multiply(13.0));
                beam(w, 4, a, b, 0.55f, 11);
                addBurst(w, 4, b, 2.6f, 12);
                lineDamage(w, p, a, b, 1.4f, 9f, null, 0, 0);
            }
            case 2 -> {
                spawnStatic(w, 4, KIND_CIRCLE, ground, 2.7f, 3.2f, 0, 0, false, 44, 4f);
                orbit(w, p, 4, fxCmd(4, KIND_ORB), 3, 1.25, 1.1, 0.4f, 60, 0.2);
                axeSlash(w, 4, eye.add(look.multiply(2.0)), p.getYaw(), 2.2f, 13);
            }
            case 3 -> {
                for (int i = 0; i < 3; i++) {
                    spawnStatic(w, 4, KIND_RING, ground, 1.4f + i * 0.5f, 6.0f + i * 0.8f, 0, 0, false, 18 + i * 4, 16f);
                }
                addBurst(w, 4, eye.add(look.multiply(3.0)), 3.0f, 14);
                sweepDamage(w, p, ground.add(look.x * 2.5, 1, look.z * 2.5), 5.0f, 10f, StatusEffects.SLOWNESS, 60, 1);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.8, 0.0, look.z * 2.8);
                DisplayEntity.ItemDisplayEntity tiger = spawnDisplay(w, 1004, c.x, c.y + 2.0, c.z,
                        2.35f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, tiger, FxType.HOVER, c.add(0, 2.0, 0), 34, 2.35f, 2.35f, 0.6f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 4, KIND_CIRCLE, ground, 4.4f, 6.2f, 0, 0, false, 44, 4f);
                addBurst(w, 4, c.add(0, 0.4, 0), 5.4f, 18);
                sweepDamage(w, p, c, 5.5f, 14f, StatusEffects.SLOWNESS, 40, 1);
            }
        }
    }

    // ---- 5 七杀剑
    private static void castSword(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                launchSlash(w, p, 5, 2.3f, 2.1f, 9f, 1.5f, 16, 0f);
                spawnStatic(w, 5, KIND_SLASH, eye.add(look.multiply(1.8)), 1.6f, 2.3f, p.getYaw() + 55f,
                        -p.getPitch(), true, 11, -25f);
            }
            case 2 -> {
                for (int i = -2; i <= 2; i++) {
                    Vec3d dir = rotateYaw(look, i * 17f);
                    launchProjectileDir(w, p, 1005, dir, 0.8f, 2.2, 7f, 1.1f, 22, 0.0, true, 120f);
                }
                spawnStatic(w, 5, KIND_RING, ground, 1.5f, 3.6f, 0, 0, false, 16, 16f);
            }
            case 3 -> {
                orbit(w, p, 5, 1005, 4, 1.45, 1.0, 0.78f, 72, 0.19);
                spawnStatic(w, 5, KIND_RING, ground, 2.0f, 3.0f, 0, 0, false, 30, 8f);
            }
            default -> {
                Vec3d c = eye.add(look.multiply(3.2)).add(0, 1.0, 0);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1005, c.x, c.y + 1.2, c.z,
                        2.5f, p.getYaw() - 30f, 12f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c.add(0, 1.2, 0), 34, 2.5f, 2.5f, 0.9f, 0f, false, 1, 0f, 0f));
                orbit(w, p, 5, 1005, 6, 2.3, 1.3, 0.72f, 70, 0.23);
                spawnStatic(w, 5, KIND_CIRCLE, ground, 4.5f, 6.4f, 0, 0, false, 44, 4f);
                for (int i = 0; i < 6; i++) {
                    Vec3d pos = ground.add(Math.cos(i * Math.PI / 3) * 3.0, 0.9, Math.sin(i * Math.PI / 3) * 3.0);
                    spawnStatic(w, 5, KIND_SLASH, pos, 1.8f, 2.6f, i * 60f, 0f, true, 15, 22f);
                }
                sweepDamage(w, p, ground, 5.2f, 14f, null, 0, 0);
            }
        }
    }

    // ---- 6 六翼天使（v17：纯金白圣光主题，全部使用金色系 fx_*_6 与 5750 圣剑 / 5751 金羽，绝不出现紫袍教皇模型）
    private static void castAngel(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        Vec3d fwd = new Vec3d(look.x, 0, look.z);
        if (fwd.lengthSquared() < 1e-4) {
            fwd = new Vec3d(0, 0, 1);
        } else {
            fwd = fwd.normalize();
        }
        Vec3d sideV = new Vec3d(-fwd.z, 0, fwd.x);
        Vec3d g0 = ground.add(0, 0.06, 0);
        float yaw = p.getYaw() + 180f;
        switch (slot) {
            case 1 -> {
                // 圣光斩：金色飞斩 + 光枪贯通 + 天降圣剑
                launchSlash(w, p, 6, 2.6f, 2.5f, 10f, 1.6f, 15, 0f);
                Vec3d a = eye.add(look.multiply(0.8));
                Vec3d b = eye.add(look.multiply(11.5));
                beam(w, 6, a, b, 0.48f, 12);
                Vec3d hit = eye.add(look.multiply(9.0));
                spawnRawFx(w, 5750, hit.add(0, 0.9, 0), 2.2f, 3.0f, 0f, 0f, true, 14, 0f);
                spawnStatic(w, 6, KIND_SLASH, hit, 1.9f, 2.7f, p.getYaw() + 60f, 18f, true, 12, 30f);
                spawnStatic(w, 6, KIND_CIRCLE, g0.add(look.x * 4.0, 0, look.z * 4.0), 1.0f, 4.6f, 0, 0, false, 16, 6f);
                addBurst(w, 6, b, 2.2f, 10);
                ambientBurst(w, 6, eye.add(look.multiply(2.0)), 0.6f, ParticleTypes.END_ROD);
                w.spawnParticles(ParticleTypes.CRIT, hit.x, hit.y, hit.z, 18, 0.7, 0.7, 0.7, 0.08);
            }
            case 2 -> {
                // 天使之翼：金羽展开 + 翼展掠风 + 环绕圣刃
                orbit(w, p, 6, fxCmd(6, KIND_SLASH), 2, 1.6, 1.9, 0.8f, 60, 0.12);
                orbit(w, p, 6, fxCmd(6, KIND_ORB), 3, 1.1, 1.2, 0.34f, 60, 0.2);
                spawnStatic(w, 6, KIND_CIRCLE, g0, 2.7f, 3.6f, 0, 0, false, 46, 4f);
                spawnStatic(w, 6, KIND_RING, g0, 1.0f, 4.2f, 0, 0, false, 22, 18f);
                // 两列金羽沿前冲方向排成展开的羽翼
                for (int i = 0; i < 12; i++) {
                    double u = (i - 5.5) / 5.5;
                    Vec3d fp = ground.add(fwd.multiply(1.4 - Math.abs(u) * 1.8)).add(sideV.multiply(u * 2.9))
                            .add(0, 1.05 + (1 - Math.abs(u)) * 1.55, 0);
                    spawnRawFx(w, 5751, fp, 0.45f, (float) (1.2 - Math.abs(u) * 0.25), 0f, 0f, true, 28, 0f);
                }
                for (int side = -1; side <= 1; side += 2) {
                    spawnStatic(w, 6, KIND_SLASH, eye.add(look.multiply(2.0)).add(sideV.multiply(side * 0.5)).add(0, 0.4, 0),
                            2.2f, 3.2f, p.getYaw() + side * 38f, 8f, true, 16, side * 34f);
                }
                ambientBurst(w, 6, eye.add(look.multiply(1.5)), 1.3f, ParticleTypes.END_ROD);
                w.spawnParticles(ParticleTypes.CRIT, ground.x, ground.y + 1.2, ground.z, 16, 1.6, 0.8, 1.6, 0.05);
            }
            case 3 -> {
                // 圣光普照：六道天降光柱 + 六柄圣剑 + 金羽环 + 双层金环
                spawnStatic(w, 6, KIND_CIRCLE, g0, 4.2f, 5.8f, 0, 0, false, 46, 5f);
                spawnStatic(w, 6, KIND_RING, g0, 1.6f, 7.4f, 0, 0, false, 26, 18f);
                spawnStatic(w, 6, KIND_RING, g0, 1.0f, 5.2f, 0, 0, false, 22, -20f);
                for (int i = 0; i < 6; i++) {
                    double a = i * Math.PI / 3;
                    Vec3d fp = ground.add(Math.cos(a) * 3.4, 0, Math.sin(a) * 3.4);
                    beam(w, 6, fp.add(0, 12.0, 0), fp.add(0, 0.1, 0), 0.62f, 16);
                    spawnRawFx(w, 5750, fp.add(0, 2.7, 0), 1.5f, 2.2f, 0f, 0f, true, 24, 0f);
                    spawnStatic(w, 6, KIND_IMPACT, fp.add(0, 0.35, 0), 1.2f, 2.4f, 0, 0, true, 12, 0f);
                }
                for (int i = 0; i < 14; i++) {
                    double a = i * Math.PI / 7;
                    double r = 4.4 + (i % 2) * 1.0;
                    Vec3d fp = ground.add(Math.cos(a) * r, 1.8 + (i % 3) * 0.8, Math.sin(a) * r);
                    spawnRawFx(w, 5751, fp, 0.32f, 0.92f, 0f, 0f, true, 30, 0f);
                }
                addBurst(w, 6, g0.add(0, 1.2, 0), 4.8f, 16);
                ambientBurst(w, 6, g0.add(0, 1.4, 0), 2.4f, ParticleTypes.END_ROD);
                sweepDamage(w, p, ground, 5.2f, 9f, null, 0, 0);
            }
            default -> {
                // 六翼天使真身：金白天使（1006 = wuhun_6）+ 三层六翼金羽 + 六圣剑 + 六圣光柱
                Vec3d c = ground.add(0, 2.5, 0);
                Vec3d fpos = c.add(fwd.multiply(1.5));
                DisplayEntity.ItemDisplayEntity angel = spawnDisplay(w, 1006, fpos.x, fpos.y, fpos.z,
                        2.55f, yaw, 0f, false, 1.0f);
                queueAdd(new Fx(w, angel, FxType.HOVER, fpos, 48, 2.55f, 2.55f, 0.7f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 6, KIND_CIRCLE, g0, 4.8f, 7.2f, 0, 0, false, 52, 4f);
                spawnStatic(w, 6, KIND_RING, g0, 1.8f, 8.4f, 0, 0, false, 26, 18f);
                spawnStatic(w, 6, KIND_RING, g0, 1.2f, 6.4f, 0, 0, false, 22, -22f);
                spawnStatic(w, 6, KIND_CIRCLE, g0, 2.0f, 4.6f, 0, 0, false, 46, -6f);
                // 三层六翼金羽（沿左右两侧自内向外展开）
                for (int side = -1; side <= 1; side += 2) {
                    for (int k = 0; k < 3; k++) {
                        for (int j = 0; j < 3; j++) {
                            double off = 1.4 + k * 0.95 + j * 0.5;
                            Vec3d wp = ground.add(fwd.multiply(1.0 - k * 0.4)).add(sideV.multiply(side * off))
                                    .add(0, 1.9 + k * 0.75 + j * 0.25, 0);
                            spawnRawFx(w, 5751, wp, 0.5f, 1.35f - k * 0.12f, 0f, 0f, true, 36, 0f);
                        }
                    }
                }
                for (int i = 0; i < 6; i++) {
                    double a = i * Math.PI / 3 + Math.PI / 6;
                    Vec3d sp = ground.add(Math.cos(a) * 4.4, 0, Math.sin(a) * 4.4);
                    spawnRawFx(w, 5750, sp.add(0, 2.7, 0), 1.4f, 2.0f, 0f, 0f, true, 30, 0f);
                    beam(w, 6, ground.add(Math.cos(a) * 3.0, 11.0, Math.sin(a) * 3.0), ground.add(Math.cos(a) * 3.0, 0.15, Math.sin(a) * 3.0), 0.5f, 14);
                }
                addBurst(w, 6, g0.add(0, 1.4, 0), 5.6f, 18);
                ambientBurst(w, 6, c, 3.3f, ParticleTypes.END_ROD);
                w.spawnParticles(ParticleTypes.END_ROD, c.x, c.y + 1.0, c.z, 40, 1.8, 1.6, 1.8, 0.06);
                sweepDamage(w, p, ground, 5.5f, 14f, null, 0, 0);
            }
        }
    }

    // ---- 7 蓝银皇
    private static void castBlueSilver(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                for (int i = 1; i <= 4; i++) {
                    Vec3d pos = ground.add(look.x * i * 2.1, 0.12, look.z * i * 2.1);
                    spawnStatic(w, 7, KIND_RING, pos, 0.9f + i * 0.25f, 2.4f + i * 0.3f, 0, 0, false, 22 + i * 2, 15f);
                    spawnStatic(w, 7, KIND_IMPACT, pos.add(0, 0.5, 0), 0.9f, 1.8f, 0, 0, true, 12, 0f);
                }
                lineDamage(w, p, ground, ground.add(look.x * 8, 1, look.z * 8), 1.8f, 8f, StatusEffects.SLOWNESS, 60, 1);
            }
            case 2 -> {
                Vec3d c = ground.add(look.x * 5.0, 0.0, look.z * 5.0);
                for (int i = 0; i < 4; i++) {
                    spawnStatic(w, 7, KIND_RING, c.add(0, 0.25 + i * 0.8, 0), 2.3f, 3.1f, 0, 0, false, 40 + i * 2, 4f + i * 4f);
                }
                spawnStatic(w, 7, KIND_CIRCLE, c.add(0, 0.08, 0), 3.0f, 3.8f, 0, 0, false, 46, 5f);
                sweepDamage(w, p, c.add(0, 1, 0), 3.2f, 8f, StatusEffects.SLOWNESS, 80, 2);
            }
            case 3 -> {
                launchProjectile(w, p, 1007, 1.15f, 2.5, 9f, 2.0f, 24, 0.0, true, 40f);
                launchSlash(w, p, 7, 1.9f, 2.6f, 8f, 1.2f, 14, 0f);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.6, 1.8, look.z * 2.6);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1007, c.x, c.y, c.z,
                        2.45f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 34, 2.45f, 2.45f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 7, KIND_CIRCLE, ground, 4.6f, 6.4f, 0, 0, false, 44, 4f);
                for (int i = 0; i < 4; i++) {
                    spawnStatic(w, 7, KIND_RING, ground, 1.8f + i * 0.5f, 6.2f + i * 0.5f, 0, 0, false, 24 + i * 5, 14f);
                }
                sweepDamage(w, p, ground, 5.5f, 13f, StatusEffects.SLOWNESS, 80, 2);
            }
        }
    }

    // ---- 8 碧磷蛇皇
    private static void castSnake(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                for (int i = -1; i <= 1; i += 2) {
                    launchSlash(w, p, 8, 1.45f, 2.3f, 8f, 1.4f, 14, i * 16f);
                }
                Vec3d end = launchProjectile(w, p, 1008, 1.0f, 2.1, 8f, 1.6f, 22, 0.0, true, 28f);
                poisonNear(w, end == null ? eye.add(look.multiply(6)) : end, 2.0f, 3);
            }
            case 2 -> {
                Vec3d c = ground.add(look.x * 4.5, 0.0, look.z * 4.5);
                spawnStatic(w, 8, KIND_CIRCLE, c.add(0, 0.08, 0), 3.0f, 4.2f, 0, 0, false, 66, 3f);
                for (int i = 0; i < 3; i++) {
                    spawnStatic(w, 8, KIND_RING, c.add(0, 0.3 + i * 0.6, 0), 2.0f + i * 0.3f, 3.8f + i * 0.3f,
                            0, 0, false, 50 + i * 3, 6f - i * 2f);
                }
                orbit(w, p, 8, fxCmd(8, KIND_ORB), 4, 2.3, 1.0, 0.5f, 60, 0.13);
                poisonNear(w, c.add(0, 1, 0), 3.8f, 4);
            }
            case 3 -> {
                Vec3d c = ground.add(look.x * 3.4, 1.9, look.z * 3.4);
                DisplayEntity.ItemDisplayEntity snake = spawnDisplay(w, 1008, c.x, c.y, c.z,
                        1.9f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, snake, FxType.HOVER, c, 26, 1.9f, 1.9f, 0.7f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 8, KIND_RING, ground, 2.0f, 6.4f, 0, 0, false, 22, 15f);
                addBurst(w, 8, c, 2.6f, 12);
                sweepDamage(w, p, c.add(0, -0.8, 0), 4.2f, 10f, StatusEffects.SLOWNESS, 60, 1);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.5, 2.1, look.z * 2.5);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1008, c.x, c.y, c.z,
                        2.5f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 36, 2.5f, 2.5f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 8, KIND_CIRCLE, ground, 4.6f, 6.4f, 0, 0, false, 46, 4f);
                addBurst(w, 8, ground.add(0, 1, 0), 5.5f, 18);
                sweepDamage(w, p, ground, 5.6f, 14f, StatusEffects.SLOWNESS, 80, 2);
                poisonNear(w, ground.add(0, 1, 0), 5.5f, 6);
            }
        }
    }

    // ---- 9 幽冥灵猫
    private static void castCat(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                launchSlash(w, p, 9, 2.4f, 2.0f, 9f, 1.2f, 12, 0f);
                launchSlash(w, p, 9, 2.0f, 1.8f, 8f, 1.0f, 14, 28f);
                spawnStatic(w, 9, KIND_IMPACT, eye.add(look.multiply(3.5)), 1.4f, 2.4f, 0, 0, true, 10, 0f);
            }
            case 2 -> {
                for (int i = 1; i <= 3; i++) {
                    Vec3d pos = eye.add(look.multiply(i * 1.8)).add(0, 0.6, 0);
                    spawnStatic(w, 9, KIND_SLASH, pos, 1.5f, 2.2f, p.getYaw() + i * 25f, 0, true, 15 + i * 2, 30f);
                }
                orbit(w, p, 9, fxCmd(9, KIND_ORB), 3, 1.2, 0.95, 0.35f, 45, 0.26);
                spawnStatic(w, 9, KIND_RING, ground, 1.8f, 3.0f, 0, 0, false, 24, 14f);
            }
            case 3 -> {
                Vec3d c = eye.add(look.multiply(2.8)).add(0, 0.2, 0);
                for (int yawOff : new int[]{-38, 38}) {
                    spawnStatic(w, 9, KIND_SLASH, c, 2.4f, 3.2f, p.getYaw() + yawOff, 0f, true, 16, 26f);
                }
                addBurst(w, 9, c, 3.2f, 16);
                damageBox(w, p, new Box(c, c).expand(2.8), 11f, StatusEffects.SLOWNESS, 30, 0);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.8, 2.0, look.z * 2.8);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1009, c.x, c.y, c.z,
                        2.4f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 34, 2.4f, 2.4f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 9, KIND_CIRCLE, ground, 4.5f, 6.2f, 0, 0, false, 44, 4f);
                for (int i = 0; i < 4; i++) {
                    spawnStatic(w, 9, KIND_SLASH, ground.add(look.x * 2 + Math.cos(i * 1.57) * 2.2, 1.1 + i * 0.25,
                            look.z * 2 + Math.sin(i * 1.57) * 2.2), 1.9f, 2.8f, i * 45f, 15f, true, 20, 30f);
                }
                sweepDamage(w, p, ground, 5.2f, 14f, StatusEffects.SLOWNESS, 40, 1);
            }
        }
    }

    // ---- 10 奇茸通天菊
    private static void castChrysanthemum(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                for (int i = -2; i <= 2; i++) {
                    Vec3d dir = rotateYaw(look, i * 11f);
                    launchOrbProjectile(w, p, 10, dir, 0.38f, 3.0, 6f, 0.8f, 22, 0.0);
                }
                spawnStatic(w, 10, KIND_RING, ground, 1.0f, 2.2f, 0, 0, false, 14, 16f);
            }
            case 2 -> {
                spawnStatic(w, 10, KIND_CIRCLE, ground, 2.8f, 3.4f, 0, 0, false, 52, 4f);
                orbit(w, p, 10, fxCmd(10, KIND_ORB), 4, 1.3, 1.15, 0.36f, 66, 0.18);
                spawnStatic(w, 10, KIND_RING, ground, 1.6f, 3.8f, 0, 0, false, 30, 10f);
            }
            case 3 -> {
                Vec3d c = ground.add(look.x * 4.0, 0.0, look.z * 4.0);
                spawnStatic(w, 10, KIND_CIRCLE, c.add(0, 0.08, 0), 3.2f, 4.4f, 0, 0, false, 48, 4f);
                for (int i = 0; i < 8; i++) {
                    double a = i * Math.PI / 4;
                    Vec3d pos = c.add(Math.cos(a) * 2.6, 0.5, Math.sin(a) * 2.6);
                    spawnStatic(w, 10, KIND_IMPACT, pos, 1.0f, 2.2f, 0, 0, true, 15 + i % 3 * 3, 0f);
                    spawnStatic(w, 10, KIND_ORB, pos.add(0, 0.7, 0), 0.45f, 0.32f, 0, 0, false, 30, 14f);
                }
                sweepDamage(w, p, c.add(0, 1, 0), 3.6f, 10f, null, 0, 0);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.4, 2.0, look.z * 2.4);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1010, c.x, c.y, c.z,
                        2.5f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 34, 2.5f, 2.5f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 10, KIND_CIRCLE, ground, 4.6f, 6.4f, 0, 0, false, 44, 4f);
                orbit(w, p, 10, fxCmd(10, KIND_ORB), 6, 2.0, 1.3, 0.45f, 70, 0.22);
                for (int i = 0; i < 5; i++) {
                    double a = i * Math.PI * 2 / 5;
                    spawnStatic(w, 10, KIND_IMPACT, ground.add(Math.cos(a) * 3.4, 0.6, Math.sin(a) * 3.4),
                            1.2f, 2.5f, 0, 0, true, 16, 0f);
                }
                sweepDamage(w, p, ground, 5.2f, 13f, null, 0, 0);
            }
        }
    }

    // ---- 11 死亡蛛皇
    private static void castSpider(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                for (int i = 1; i <= 3; i++) {
                    Vec3d pos = ground.add(look.x * i * 2.2, 0.15, look.z * i * 2.2);
                    spawnStatic(w, 11, KIND_RING, pos, 1.4f, 1.9f, 0, 0, false, 30 + i * 2, -(12f + i * 4f));
                }
                lineDamage(w, p, ground, ground.add(look.x * 7.5, 1, look.z * 7.5), 1.6f, 7f,
                        StatusEffects.SLOWNESS, 80, 2);
            }
            case 2 -> {
                Vec3d end = launchOrbProjectile(w, p, 11, look, 0.62f, 2.7, 8f, 2.3f, 26, 0.0);
                poisonNear(w, end == null ? eye.add(look.multiply(7)) : end, 2.3f, 4);
                addBurst(w, 11, end == null ? eye.add(look.multiply(7)) : end, 2.4f, 12);
            }
            case 3 -> {
                Vec3d c = ground.add(look.x * 3.0, 0.0, look.z * 3.0);
                spawnStatic(w, 11, KIND_CIRCLE, c.add(0, 0.08, 0), 3.8f, 5.2f, 0, 0, false, 52, 3f);
                for (int i = 0; i < 3; i++) {
                    spawnStatic(w, 11, KIND_RING, c.add(0, 0.25 + i * 0.6, 0), 2.4f + i * 0.5f, 5.4f + i * 0.4f,
                            0, 0, false, 34 + i * 4, 10f - i * 2f);
                }
                orbit(w, p, 11, fxCmd(11, KIND_ORB), 4, 2.0, 1.1, 0.5f, 60, 0.16);
                sweepDamage(w, p, c.add(0, 1, 0), 4.6f, 10f, StatusEffects.SLOWNESS, 90, 2);
                poisonNear(w, c.add(0, 1, 0), 4.6f, 4);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.6, 2.0, look.z * 2.6);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1011, c.x, c.y, c.z,
                        2.45f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 36, 2.45f, 2.45f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 11, KIND_CIRCLE, ground, 4.8f, 6.6f, 0, 0, false, 46, 4f);
                for (int i = 0; i < 6; i++) {
                    double a = i * Math.PI / 3;
                    Vec3d pos = ground.add(Math.cos(a) * 3.0, 0.5, Math.sin(a) * 3.0);
                    spawnStatic(w, 11, KIND_IMPACT, pos, 1.0f, 2.1f, 0, 0, true, 16, 0f);
                }
                sweepDamage(w, p, ground, 5.6f, 14f, StatusEffects.SLOWNESS, 100, 2);
                poisonNear(w, ground.add(0, 1, 0), 5.5f, 6);
            }
        }
    }

    // ---- 12 鬼魅
    private static void castGhost(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                Vec3d c = eye.add(look.multiply(2.0));
                spawnStatic(w, 12, KIND_SLASH, c, 1.7f, 2.5f, p.getYaw() - 32f, 0, true, 12, 25f);
                spawnStatic(w, 12, KIND_SLASH, c, 1.7f, 2.5f, p.getYaw() + 32f, 0, true, 12, -25f);
                spawnStatic(w, 12, KIND_SLASH, c.add(0, -0.15, 0), 1.5f, 2.3f, p.getYaw(), 0, true, 12, 0f);
                damageBox(w, p, new Box(c, c).expand(2.2), 8f, StatusEffects.SLOWNESS, 30, 0);
            }
            case 2 -> {
                orbit(w, p, 12, fxCmd(12, KIND_ORB), 3, 1.3, 1.3, 0.4f, 50, 0.24);
                for (int i = -1; i <= 1; i += 2) {
                    Vec3d pos = eye.add(look.multiply(1.6 + i * 0.7)).add(0, 0.1, 0);
                    spawnStatic(w, 12, KIND_SLASH, pos, 1.4f, 2.1f, p.getYaw() + i * 40f, 12f, true, 18, i * 18f);
                }
                spawnStatic(w, 12, KIND_RING, ground, 1.6f, 2.9f, 0, 0, false, 30, 12f);
            }
            case 3 -> {
                Vec3d end = launchProjectile(w, p, 1012, 1.2f, 2.3, 8.5f, 2.5f, 26, 0.0, true, 55f);
                addBurst(w, 12, end == null ? eye.add(look.multiply(7)) : end, 2.8f, 14);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.6, 2.2, look.z * 2.6);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1012, c.x, c.y, c.z,
                        2.5f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 36, 2.5f, 2.5f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 12, KIND_CIRCLE, ground, 4.6f, 6.4f, 0, 0, false, 46, 4f);
                orbit(w, p, 12, fxCmd(12, KIND_ORB), 5, 2.0, 1.4, 0.5f, 70, 0.2);
                sweepDamage(w, p, ground, 5.4f, 14f, StatusEffects.SLOWNESS, 80, 2);
            }
        }
    }

    // ---- 13 七宝琉璃塔
    private static void castPagoda(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                Vec3d a = eye.add(look.multiply(0.8));
                Vec3d b = eye.add(look.multiply(10.0));
                beam(w, 13, a, b, 0.5f, 11);
                boltOrbs(w, 13, a, b, 6);
                addBurst(w, 13, b, 2.2f, 11);
                lineDamage(w, p, a, b, 1.2f, 7f, null, 0, 0);
            }
            case 2 -> {
                spawnStatic(w, 13, KIND_CIRCLE, ground, 3.0f, 3.6f, 0, 0, false, 56, 4f);
                orbit(w, p, 13, fxCmd(13, KIND_ORB), 4, 1.5, 1.15, 0.38f, 76, 0.17);
                spawnStatic(w, 13, KIND_RING, ground, 1.8f, 3.6f, 0, 0, false, 30, 9f);
            }
            case 3 -> {
                spawnStatic(w, 13, KIND_CIRCLE, ground, 3.2f, 4.0f, 0, 0, false, 44, 5f);
                for (int i = 0; i < 3; i++) {
                    spawnStatic(w, 13, KIND_RING, ground, 1.4f + i * 0.4f, 5.2f + i * 0.5f, 0, 0, false, 22 + i * 5, 14f);
                }
                orbit(w, p, 13, fxCmd(13, KIND_ORB), 6, 1.7, 1.4, 0.4f, 70, 0.2);
            }
            default -> {
                Vec3d c = eye.add(look.multiply(2.4)).add(0, 1.2, 0);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1013, c.x, c.y, c.z,
                        2.7f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 40, 2.7f, 2.7f, 0.5f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 13, KIND_CIRCLE, ground, 4.8f, 6.8f, 0, 0, false, 48, 4f);
                for (int i = 0; i < 3; i++) {
                    spawnStatic(w, 13, KIND_RING, ground, 2.0f + i * 0.5f, 6.4f + i * 0.4f, 0, 0, false, 30 + i * 5, 11f);
                }
                orbit(w, p, 13, fxCmd(13, KIND_ORB), 6, 2.4, 1.5, 0.5f, 76, 0.19);
                ambientBurst(w, 13, ground.add(0, 1.2, 0), 5.0f, ParticleTypes.END_ROD);
            }
        }
    }

    // ---- 14 九心海棠
    private static void castBegonia(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                Vec3d c = ground.add(look.x * 4.5, 0.0, look.z * 4.5);
                for (int i = 0; i < 7; i++) {
                    double a = i * Math.PI * 2 / 7;
                    double r = 1.2 + (i % 3) * 0.9;
                    Vec3d pos = c.add(Math.cos(a) * r, 1.6 + (i % 2) * 1.2, Math.sin(a) * r);
                    spawnStatic(w, 14, KIND_ORB, pos, 0.42f, 0.26f, 0, 0, false, 26 + i, 18f);
                    spawnStatic(w, 14, KIND_IMPACT, c.add(Math.cos(a) * r, 0.4, Math.sin(a) * r),
                            0.9f, 1.9f, 0, 0, true, 16 + i % 3 * 3, 0f);
                }
                spawnStatic(w, 14, KIND_CIRCLE, c.add(0, 0.08, 0), 3.2f, 4.0f, 0, 0, false, 42, 4f);
            }
            case 2 -> {
                spawnStatic(w, 14, KIND_CIRCLE, ground, 2.9f, 3.5f, 0, 0, false, 52, 4f);
                orbit(w, p, 14, fxCmd(14, KIND_ORB), 3, 1.3, 1.1, 0.38f, 66, 0.19);
                spawnStatic(w, 14, KIND_RING, ground, 1.7f, 3.4f, 0, 0, false, 28, 10f);
            }
            case 3 -> {
                spawnStatic(w, 14, KIND_CIRCLE, ground, 4.2f, 5.6f, 0, 0, false, 44, 4f);
                for (int i = 0; i < 6; i++) {
                    double a = i * Math.PI / 3 + 0.3;
                    Vec3d top = ground.add(Math.cos(a) * 3.0, 8.0, Math.sin(a) * 3.0);
                    Vec3d bot = ground.add(Math.cos(a) * 3.0, 0.2, Math.sin(a) * 3.0);
                    beam(w, 14, top, bot, 0.42f, 11);
                    spawnStatic(w, 14, KIND_IMPACT, bot, 1.1f, 2.2f, 0, 0, true, 14, 0f);
                }
                sweepDamage(w, p, ground, 5.2f, 8f, null, 0, 0);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.4, 2.0, look.z * 2.4);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1014, c.x, c.y, c.z,
                        2.5f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 36, 2.5f, 2.5f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 14, KIND_CIRCLE, ground, 4.7f, 6.6f, 0, 0, false, 46, 4f);
                for (int i = 0; i < 8; i++) {
                    double a = i * Math.PI / 4;
                    Vec3d pos = ground.add(Math.cos(a) * 3.2, 0.6 + (i % 2) * 0.8, Math.sin(a) * 3.2);
                    spawnStatic(w, 14, KIND_ORB, pos.add(0, 1.4, 0), 0.55f, 0.34f, 0, 0, false, 34, 14f);
                    spawnStatic(w, 14, KIND_IMPACT, ground.add(Math.cos(a) * 3.2, 0.35, Math.sin(a) * 3.2),
                            1.1f, 2.3f, 0, 0, true, 16, 0f);
                }
                ambientBurst(w, 14, ground.add(0, 1.0, 0), 5.0f, ParticleTypes.HEART);
            }
        }
    }

    // ---- 15 香肠
    private static void castSausage(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1, 2 -> {
                Vec3d front = eye.add(look.multiply(1.8)).add(0, -0.1, 0);
                spawnStatic(w, 15, KIND_RING, ground, 1.6f, 2.8f, 0, 0, false, 30, 8f);
                spawnStatic(w, 15, KIND_ORB, front, 0.5f, 0.35f, 0, 0, false, 40, 12f);
                if (slot == 1) ambientBurst(w, 15, front, 1.2f, ParticleTypes.HEART);
            }
            case 3 -> {
                spawnStatic(w, 15, KIND_CIRCLE, ground, 2.6f, 3.2f, 0, 0, false, 48, 4f);
                orbit(w, p, 15, fxCmd(15, KIND_ORB), 3, 1.3, 1.1, 0.34f, 60, 0.2);
                spawnStatic(w, 15, KIND_RING, ground, 1.6f, 3.4f, 0, 0, false, 26, 11f);
            }
            default -> {
                Vec3d c = eye.add(look.multiply(2.2)).add(0, 0.8, 0);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1015, c.x, c.y, c.z,
                        2.3f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 34, 2.3f, 2.3f, 0.7f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 15, KIND_CIRCLE, ground, 4.4f, 6.2f, 0, 0, false, 46, 4f);
                orbit(w, p, 15, fxCmd(15, KIND_ORB), 7, 2.2, 1.4, 0.42f, 70, 0.21);
                for (int i = 0; i < 5; i++) {
                    double a = i * Math.PI * 2 / 5;
                    spawnStatic(w, 15, KIND_IMPACT, ground.add(Math.cos(a) * 3.2, 0.5, Math.sin(a) * 3.2),
                            1.1f, 2.3f, 0, 0, true, 16, 0f);
                }
                ambientBurst(w, 15, c, 3.0f, ParticleTypes.HEART);
            }
        }
    }

    // ---- 16 柔骨兔
    private static void castRabbit(ServerWorld w, ServerPlayerEntity p, Vec3d eye, Vec3d look, Vec3d ground, int slot) {
        switch (slot) {
            case 1 -> {
                launchSlash(w, p, 16, 2.7f, 2.1f, 8f, 1.2f, 12, 0f);
                launchSlash(w, p, 16, 2.2f, 1.9f, 8f, 1.1f, 14, 20f);
                spawnStatic(w, 16, KIND_IMPACT, eye.add(look.multiply(3.2)), 1.3f, 2.2f, 0, 0, true, 10, 0f);
            }
            case 2 -> {
                for (int i = 1; i <= 3; i++) {
                    spawnStatic(w, 16, KIND_SLASH, eye.add(look.multiply(i * 1.7)).add(0, -0.2, 0),
                            1.4f, 2.0f, p.getYaw() + 180f, 0, true, 16 + i * 3, 25f);
                }
                spawnStatic(w, 16, KIND_RING, ground, 1.5f, 3.2f, 0, 0, false, 24, 14f);
            }
            case 3 -> {
                Vec3d c = ground.add(look.x * 2.0, 0.0, look.z * 2.0);
                spawnStatic(w, 16, KIND_RING, c.add(0, 0.1, 0), 1.2f, 5.0f, 0, 0, false, 20, 18f);
                spawnStatic(w, 16, KIND_IMPACT, c.add(0, 0.8, 0), 1.8f, 3.6f, 0, 0, true, 14, 0f);
                sweepDamage(w, p, c.add(0, 1, 0), 4.0f, 10f, StatusEffects.SLOWNESS, 30, 0);
            }
            default -> {
                Vec3d c = ground.add(look.x * 2.4, 2.0, look.z * 2.4);
                DisplayEntity.ItemDisplayEntity giant = spawnDisplay(w, 1016, c.x, c.y, c.z,
                        2.4f, p.getYaw() + 180f, 0f, false, 1.0f);
                queueAdd(new Fx(w, giant, FxType.HOVER, c, 34, 2.4f, 2.4f, 0.8f, 0f, false, 1, 0f, 0f));
                spawnStatic(w, 16, KIND_CIRCLE, ground, 4.5f, 6.2f, 0, 0, false, 44, 4f);
                for (int i = 0; i < 4; i++) {
                    spawnStatic(w, 16, KIND_SLASH, ground.add(look.x * 2 + Math.cos(i * 1.57) * 2.0, 1.0 + i * 0.3,
                            look.z * 2 + Math.sin(i * 1.57) * 2.0), 1.8f, 2.7f, i * 45f, 10f, true, 18, 26f);
                }
                sweepDamage(w, p, ground, 5.2f, 13f, StatusEffects.SLOWNESS, 40, 1);
            }
        }
    }

    // ====================================================================== 通用特效组件

    private static int fxCmd(int wid, int kind) {
        return 5100 + wid * 10 + kind;
    }

    private static Vec3d rotateYaw(Vec3d v, float deg) {
        double a = Math.toRadians(deg);
        double cs = Math.cos(a), sn = Math.sin(a);
        return new Vec3d(v.x * cs - v.z * sn, v.y, v.x * sn + v.z * cs);
    }

    private static float yawOf(Vec3d dir) {
        return (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
    }

    private static float pitchOf(Vec3d dir) {
        double len = Math.sqrt(dir.x * dir.x + dir.z * dir.z);
        return (float) -Math.toDegrees(Math.atan2(dir.y, len));
    }

    private static double findGroundY(ServerWorld w, Vec3d pos) {
        BlockPos.Mutable m = BlockPos.ofFloored(pos).mutableCopy();
        for (int i = 0; i < 12; i++) {
            if (!w.getBlockState(m).isAir()) {
                return m.getY() + 1.05;
            }
            m.move(0, -1, 0);
        }
        return pos.y;
    }

    private static void spawnStatic(ServerWorld w, int wid, int kind, Vec3d pos, float s0, float s1,
                                    float yaw, float pitch, boolean billboard, int life, float yawSpin) {
        float startYaw = billboard ? 0f : yaw;
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, fxCmd(wid, kind), pos.x, pos.y, pos.z,
                s0, startYaw, billboard ? 0f : pitch, billboard, 1.0f);
        queueAdd(new Fx(w, e, FxType.STATIC, pos, life, s0, s1, startYaw, yawSpin, billboard, 0, 0f, 0f));
    }

    private static void addBurst(ServerWorld w, int wid, Vec3d pos, float radius, int life) {
        spawnStatic(w, wid, KIND_IMPACT, pos, radius * 0.55f, radius * 1.35f, 0, 0, true, life, 0f);
        spawnStatic(w, wid, KIND_RING, new Vec3d(pos.x, Math.max(pos.y - 0.8, findGroundY(w, pos) - 0.2), pos.z),
                radius * 0.35f, radius * 1.25f, 0, 0, false, Math.min(18, life + 2), 12f);
        spawnStatic(w, wid, KIND_SLASH, pos, radius * 0.5f, radius * 1.0f, 0, 0, true, Math.max(8, life - 3), 22f);
        ambientBurst(w, wid, pos, radius * 0.4f, ParticleTypes.END_ROD);
    }

    private static void ambientBurst(ServerWorld w, int wid, Vec3d pos, float spread, net.minecraft.particle.ParticleEffect effect) {
        w.spawnParticles(effect, pos.x, pos.y, pos.z, 14, spread, spread * 0.6, spread, 0.03);
        w.spawnParticles(ParticleTypes.CRIT, pos.x, pos.y, pos.z, 10, spread, spread * 0.5, spread, 0.08);
    }

    private static void fireParticles(ServerWorld w, Vec3d pos, float spread) {
        w.spawnParticles(ParticleTypes.FLAME, pos.x, pos.y, pos.z, 26, spread, spread, spread, 0.06);
        w.spawnParticles(ParticleTypes.LAVA, pos.x, pos.y, pos.z, 8, spread * 0.6, spread * 0.5, spread * 0.6, 0.0);
    }

    private static void beam(ServerWorld w, int wid, Vec3d from, Vec3d to, float thickness, int life) {
        Vec3d dir = to.subtract(from);
        double len = dir.length();
        if (len < 0.05) {
            return;
        }
        Vec3d mid = from.add(dir.multiply(0.5));
        float yaw = yawOf(dir);
        float pitch = pitchOf(dir);
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, fxCmd(wid, KIND_BEAM), mid.x, mid.y, mid.z,
                1.0f, yaw, pitch, false, 1.0f);
        applyDisplay(e, mid.x, mid.y, mid.z, thickness, thickness, (float) len, yaw, pitch, false);
        queueAdd(new Fx(w, e, FxType.BEAM, mid, life, thickness, thickness, yaw, 0f, false, 0, 0f, (float) len));
    }

    private static void boltOrbs(ServerWorld w, int wid, Vec3d from, Vec3d to, int count) {
        Vec3d dir = to.subtract(from);
        for (int i = 0; i <= count; i++) {
            double t = i / (double) count;
            Vec3d p = from.add(dir.multiply(t));
            // 小幅锯齿抖动
            double j = Math.sin(i * 2.3 + wid) * 0.28;
            Vec3d side = new Vec3d(-dir.z, 0, dir.x);
            if (side.lengthSquared() > 1e-4) {
                p = p.add(side.normalize().multiply(j)).add(0, Math.cos(i * 1.9) * 0.22, 0);
            }
            spawnStatic(w, wid, KIND_ORB, p, 0.75f, 0.25f, 0, 0, false, 9 + (i % 3), 16f);
            if (i % 2 == 0) {
                spawnStatic(w, wid, KIND_BOLT, p, 0.8f, 1.4f, 0, 0, true, 8, 0f);
            }
        }
    }

    private static void chainLightning(ServerWorld w, ServerPlayerEntity p, int maxTargets, float range, float damage, int jag) {
        Vec3d prev = p.getEyePos();
        // v22：连锁闪电索敌半径 +40%，与加长后的魂技距离保持一致
        range = range * 1.4f;
        List<LivingEntity> targets = w.getEntitiesByClass(LivingEntity.class,
                new Box(prev, prev).expand(range), e -> isValidTarget(p, e));
        targets.sort((a, b) -> Double.compare(a.squaredDistanceTo(p), b.squaredDistanceTo(p)));
        int n = 0;
        for (LivingEntity t : targets) {
            if (n >= maxTargets) {
                break;
            }
            Vec3d target = t.getPos().add(0, t.getHeight() * 0.55, 0);
            boltOrbs(w, 2, prev, target, jag);
            addBurst(w, 2, target, 1.4f, 9);
            t.damage(w.getDamageSources().playerAttack(p), damage);
            t.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 30, 0));
            prev = target;
            n++;
        }
    }

    private static void axeSlash(ServerWorld w, int wid, Vec3d pos, float yaw, float scale, int life) {
        spawnStatic(w, wid, KIND_SLASH, pos, scale * 0.7f, scale * 1.2f, yaw, 0f, true, life, 26f);
    }

    private static void launchSlash(ServerWorld w, ServerPlayerEntity p, int wid, float scale, float speed,
                                    float damage, float radius, int life, float yawOffset) {
        Vec3d look = p.getRotationVec(1.0f);
        Vec3d dir = rotateYaw(look, yawOffset);
        Vec3d start = p.getEyePos().add(dir.multiply(1.2));
        float yaw = yawOf(dir);
        float pitch = pitchOf(dir);
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, fxCmd(wid, KIND_SLASH), start.x, start.y, start.z,
                scale, yaw, pitch, false, 1.0f);
        Fx fx = new Fx(w, e, FxType.SLASH_PROJ, start, life, scale, scale * 1.35f, yaw, 14f, false, 0, 0f, 0f);
        fx.vel = dir.multiply(speed * 1.25f); // v22：飞行速度 +25%，有效射程更远
        fx.ownerId = p.getUuid();
        fx.damage = (int) damage;
        fx.radius = radius;
        fx.wid = wid;
        queueAdd(fx);
    }

    private static Vec3d launchProjectile(ServerWorld w, ServerPlayerEntity p, int cmd, float scale, double speed,
                                          float damage, float radius, int life, double gravity, boolean spin, float yawSpin) {
        return launchProjectileDir(w, p, cmd, p.getRotationVec(1.0f), scale, speed, damage,
                radius, life, gravity, spin, yawSpin);
    }

    private static Vec3d launchProjectileDir(ServerWorld w, ServerPlayerEntity p, int cmd, Vec3d dir, float scale,
                                             double speed, float damage, float radius, int life, double gravity,
                                             boolean spin, float yawSpin) {
        Vec3d norm = dir.normalize();
        Vec3d start = p.getEyePos().add(norm.multiply(0.9));
        float yaw = yawOf(norm);
        float pitch = pitchOf(norm);
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, cmd, start.x, start.y, start.z,
                scale, yaw, pitch, false, 1.0f);
        Fx fx = new Fx(w, e, FxType.PROJECTILE, start, life, scale, scale * 1.15f, yaw, spin ? yawSpin : 0f, false, 0, 0f, 0f);
        fx.vel = norm.multiply(speed * 1.25); // v22：投射物速度 +25%，射程更远
        fx.gravity = gravity;
        fx.ownerId = p.getUuid();
        fx.damage = (int) damage;
        fx.radius = radius;
        fx.wid = cmd >= 1000 && cmd <= 1016 ? cmd - 1000 : 1;
        fx.trail = true;
        queueAdd(fx);
        return null; // 命中位置由投射物自身计算
    }

    private static Vec3d launchOrbProjectile(ServerWorld w, ServerPlayerEntity p, int wid, Vec3d dir, float scale,
                                             double speed, float damage, float radius, int life, double gravity) {
        Vec3d norm = dir.normalize();
        Vec3d start = p.getEyePos().add(norm.multiply(0.9));
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, fxCmd(wid, KIND_ORB), start.x, start.y, start.z,
                scale, 0, 0, false, 1.0f);
        Fx fx = new Fx(w, e, FxType.PROJECTILE, start, life, scale, scale * 0.8f, 0f, 22f, false, 0, 0f, 0f);
        fx.vel = norm.multiply(speed * 1.25); // v22：法球速度 +25%，射程更远
        fx.gravity = gravity;
        fx.ownerId = p.getUuid();
        fx.damage = (int) damage;
        fx.radius = radius;
        fx.wid = wid;
        fx.trail = true;
        queueAdd(fx);
        return null;
    }

    private static void orbit(ServerWorld w, ServerPlayerEntity p, int wid, int cmd, int count,
                              double radius, double height, float scale, int life, double speed) {
        for (int i = 0; i < count; i++) {
            double a0 = i * Math.PI * 2.0 / count;
            Vec3d start = p.getPos().add(Math.cos(a0) * radius, height, Math.sin(a0) * radius);
            DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, cmd, start.x, start.y, start.z,
                    scale, 0, 0, false, 1.0f);
            Fx fx = new Fx(w, e, FxType.ORBIT, start, life, scale, scale, 0f, 6f, false, 0, 0f, 0f);
            fx.ownerId = p.getUuid();
            fx.orbitAngle = a0;
            fx.orbitRadius = radius;
            fx.orbitHeight = height;
            fx.orbitSpeed = speed;
            fx.wid = wid;
            queueAdd(fx);
        }
    }

    private static void lineDamage(ServerWorld w, ServerPlayerEntity p, Vec3d a, Vec3d b, float radius,
                                   float damage, net.minecraft.entity.effect.StatusEffect effect, int dur, int amp) {
        // v22：直线判定半径 +40%
        radius = radius * 1.4f;
        Box box = new Box(a, b).expand(radius);
        for (LivingEntity t : w.getEntitiesByClass(LivingEntity.class, box, e -> isValidTarget(p, e))) {
            Vec3d c = t.getPos().add(0, t.getHeight() * 0.5, 0);
            if (c.isInRange(a, radius + 0.6) || distanceToSegment(c, a, b) <= radius + 0.6) {
                t.damage(w.getDamageSources().playerAttack(p), damage);
                if (effect != null) {
                    t.addStatusEffect(new StatusEffectInstance(effect, dur, amp));
                }
            }
        }
    }

    private static double distanceToSegment(Vec3d p, Vec3d a, Vec3d b) {
        Vec3d ab = b.subtract(a);
        double l2 = ab.lengthSquared();
        if (l2 < 1e-6) {
            return p.distanceTo(a);
        }
        double t = MathHelper.clamp(p.subtract(a).dotProduct(ab) / l2, 0.0, 1.0);
        return p.distanceTo(a.add(ab.multiply(t)));
    }

    private static void sweepDamage(ServerWorld w, ServerPlayerEntity p, Vec3d center, float radius, float damage,
                                    net.minecraft.entity.effect.StatusEffect effect, int dur, int amp) {
        // v22：范围魂技判定半径 +55% 且至少外扩 1 格（与数据包距离扩张一致）
        radius = radius * 1.55f + 1.0f;
        Box box = new Box(center, center).expand(radius, radius + 1.0, radius);
        for (LivingEntity t : w.getEntitiesByClass(LivingEntity.class, box, e -> isValidTarget(p, e))) {
            if (t.getPos().add(0, t.getHeight() * 0.5, 0).distanceTo(center) <= radius + 0.8) {
                t.damage(w.getDamageSources().playerAttack(p), damage);
                if (effect != null) {
                    t.addStatusEffect(new StatusEffectInstance(effect, dur, amp));
                }
            }
        }
    }

    private static void damageBox(ServerWorld w, ServerPlayerEntity p, Box box, float damage,
                                  net.minecraft.entity.effect.StatusEffect effect, int dur, int amp) {
        for (LivingEntity t : w.getEntitiesByClass(LivingEntity.class, box, e -> isValidTarget(p, e))) {
            t.damage(w.getDamageSources().playerAttack(p), damage);
            if (effect != null) {
                t.addStatusEffect(new StatusEffectInstance(effect, dur, amp));
            }
        }
    }

    private static void igniteNear(ServerWorld w, Vec3d pos, float radius, int seconds) {
        for (LivingEntity t : w.getEntitiesByClass(LivingEntity.class, new Box(pos, pos).expand(radius),
                e -> e instanceof MobEntity)) {
            t.setOnFireFor(seconds);
        }
    }

    private static void poisonNear(ServerWorld w, Vec3d pos, float radius, int seconds) {
        for (LivingEntity t : w.getEntitiesByClass(LivingEntity.class, new Box(pos, pos).expand(radius),
                e -> e instanceof MobEntity)) {
            t.addStatusEffect(new StatusEffectInstance(StatusEffects.POISON, seconds * 20, 0));
        }
    }

    private static boolean isValidTarget(ServerPlayerEntity owner, LivingEntity e) {
        if (e == owner || !e.isAlive() || e.isSpectator()) {
            return false;
        }
        if (e instanceof VillagerEntity) {
            return false;
        }
        if (e.getCommandTags().contains("dl_npc") || e.getCommandTags().contains("dl_no_skill_damage")) {
            return false;
        }
        return true;
    }

    // ====================================================================== 实体生命周期

    private enum FxType { STATIC, SLASH_PROJ, PROJECTILE, ORBIT, HOVER, BEAM }

    private static final class Fx {
        final ServerWorld world;
        final DisplayEntity.ItemDisplayEntity entity;
        final FxType type;
        Vec3d pos;
        int age = 0;
        final int maxAge;
        final float s0;
        final float s1;
        float yaw;
        float yawSpin;
        final boolean billboard;
        int wid;
        Vec3d vel = Vec3d.ZERO;
        double gravity = 0.0;
        UUID ownerId;
        int damage = 0;
        float radius = 1.0f;
        boolean hit = false;
        boolean trail = false;
        double orbitAngle, orbitRadius, orbitHeight, orbitSpeed;
        float beamLen = 0f;

        Fx(ServerWorld world, DisplayEntity.ItemDisplayEntity entity, FxType type, Vec3d pos, int maxAge,
           float s0, float s1, float yaw, float yawSpin, boolean billboard, int damage, float radius, float beamLen) {
            this.world = world;
            this.entity = entity;
            this.type = type;
            this.pos = pos;
            this.maxAge = maxAge;
            this.s0 = s0;
            this.s1 = s1;
            this.yaw = yaw;
            this.yawSpin = yawSpin;
            this.billboard = billboard;
            this.damage = damage;
            this.radius = radius;
            this.beamLen = beamLen;
        }
    }

    private static void tickActive() {
        flushPending();
        Iterator<Fx> it = ACTIVE.iterator();
        while (it.hasNext()) {
            Fx fx = it.next();
            if (fx.entity == null || fx.entity.isRemoved() || fx.age >= fx.maxAge) {
                if (fx.entity != null) {
                    fx.entity.discard();
                }
                it.remove();
                continue;
            }
            fx.age++;
            try {
                tickOne(fx);
            } catch (Exception ignored) {
            }
        }
        // 上限保护，避免极端刷屏
        while (ACTIVE.size() > 380) {
            Fx fx = ACTIVE.remove(0);
            if (fx.entity != null) {
                fx.entity.discard();
            }
        }
        flushPending();
    }

    private static void queueAdd(Fx fx) {
        if (fx != null) {
            PENDING.add(fx);
        }
    }

    private static void flushPending() {
        if (PENDING.isEmpty()) {
            return;
        }
        ACTIVE.addAll(PENDING);
        PENDING.clear();
        while (ACTIVE.size() > 380) {
            Fx drop = ACTIVE.remove(0);
            if (drop.entity != null) {
                drop.entity.discard();
            }
        }
    }

    private static void tickOne(Fx fx) {
        float t = Math.min(1.0f, fx.age / (float) Math.max(1, fx.maxAge));
        switch (fx.type) {
            case STATIC, HOVER -> {
                float sc = fx.s0 + (fx.s1 - fx.s0) * easeOut(t);
                fx.yaw += fx.yawSpin;
                Vec3d p = fx.pos;
                if (fx.type == FxType.HOVER) {
                    p = fx.pos.add(0, Math.sin(fx.age * 0.25) * 0.18, 0);
                }
                applyDisplay(fx.entity, p.x, p.y, p.z, sc, fx.billboard ? 0f : fx.yaw, 0f, fx.billboard);
            }
            case SLASH_PROJ -> {
                Vec3d next = fx.pos.add(fx.vel);
                fx.pos = next;
                float sc = fx.s0 + (fx.s1 - fx.s0) * t;
                fx.yaw += fx.yawSpin * 0.4f;
                applyDisplay(fx.entity, next.x, next.y, next.z, sc, fx.yaw, 0f, true);
                if (fx.age % 2 == 0) {
                    spawnTrail(fx, next, 0.75f);
                }
                if (checkHit(fx, next)) {
                    fx.hit = true;
                }
                if (fx.hit || blockHit(fx.world, next)) {
                    finishProjectile(fx, next);
                }
            }
            case PROJECTILE -> {
                fx.vel = fx.vel.add(0, -fx.gravity, 0);
                Vec3d next = fx.pos.add(fx.vel);
                fx.pos = next;
                float sc = fx.s0 + (fx.s1 - fx.s0) * t;
                fx.yaw += fx.yawSpin;
                applyDisplay(fx.entity, next.x, next.y, next.z, sc, fx.yaw, pitchOf(fx.vel), false);
                if (fx.trail && fx.age % 1 == 0) {
                    spawnTrail(fx, next, 0.55f);
                }
                if (checkHit(fx, next)) {
                    fx.hit = true;
                }
                if (fx.hit || blockHit(fx.world, next)) {
                    finishProjectile(fx, next);
                }
            }
            case ORBIT -> {
                ServerPlayerEntity owner = fx.world.getServer() == null ? null
                        : fx.world.getServer().getPlayerManager().getPlayer(fx.ownerId);
                if (owner == null || owner.getWorld() != fx.world) {
                    fx.age = fx.maxAge;
                    return;
                }
                fx.orbitAngle += fx.orbitSpeed;
                Vec3d base = owner.getPos();
                Vec3d p = base.add(Math.cos(fx.orbitAngle) * fx.orbitRadius,
                        fx.orbitHeight + Math.sin(fx.orbitAngle * 1.7) * 0.18,
                        Math.sin(fx.orbitAngle) * fx.orbitRadius);
                fx.yaw += fx.yawSpin;
                fx.pos = p;
                float sc = fx.s0;
                applyDisplay(fx.entity, p.x, p.y, p.z, sc, fx.yaw, 0f, false);
            }
            case BEAM -> {
                float th = fx.s0 * (1.0f - 0.75f * t);
                applyDisplay(fx.entity, fx.pos.x, fx.pos.y, fx.pos.z, Math.max(0.08f, th), Math.max(0.08f, th),
                        fx.beamLen, fx.yaw, 0f, false);
            }
        }
    }

    private static float easeOut(float t) {
        return 1.0f - (1.0f - t) * (1.0f - t);
    }

    private static void spawnTrail(Fx fx, Vec3d pos, float scale) {
        int wid = MathHelper.clamp(fx.wid, 1, 16);
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(fx.world, fxCmd(wid, KIND_ORB), pos.x, pos.y, pos.z,
                scale, 0, 0, false, 1.0f);
        Fx tr = new Fx(fx.world, e, FxType.STATIC, pos, 8, scale, 0.05f, 0f, 20f, false, 0, 0f, 0f);
        queueAdd(tr);
    }

    private static boolean blockHit(ServerWorld w, Vec3d pos) {
        BlockPos bp = BlockPos.ofFloored(pos);
        BlockState st = w.getBlockState(bp);
        return !st.isAir() && !st.getCollisionShape(w, bp).isEmpty();
    }

    private static boolean checkHit(Fx fx, Vec3d pos) {
        ServerPlayerEntity owner = fx.world.getServer() == null ? null
                : fx.world.getServer().getPlayerManager().getPlayer(fx.ownerId);
        List<LivingEntity> list = fx.world.getEntitiesByClass(LivingEntity.class,
                new Box(pos, pos).expand(Math.max(0.6, fx.radius * 0.65)),
                e -> (owner == null ? (e instanceof MobEntity) : isValidTarget(owner, e)));
        if (list.isEmpty()) {
            return false;
        }
        LivingEntity target = list.get(0);
        spawnImpactDamage(fx, owner, target, pos);
        return true;
    }

    private static void spawnImpactDamage(Fx fx, ServerPlayerEntity owner, LivingEntity target, Vec3d pos) {
        int wid = MathHelper.clamp(fx.wid, 1, 16);
        Vec3d center = target.getPos().add(0, target.getHeight() * 0.5, 0);
        addBurst(fx.world, wid, center, Math.max(1.2f, fx.radius), 13);
        net.minecraft.entity.damage.DamageSource src = owner != null
                ? fx.world.getDamageSources().playerAttack(owner)
                : fx.world.getDamageSources().magic();
        if (fx.damage > 0) {
            for (LivingEntity e : fx.world.getEntitiesByClass(LivingEntity.class,
                    new Box(center, center).expand(fx.radius),
                    e -> (owner == null ? (e instanceof MobEntity) : isValidTarget(owner, e)))) {
                e.damage(src, fx.damage);
                if (wid == 3) {
                    e.setOnFireFor(3);
                } else if (wid == 8 || wid == 11) {
                    e.addStatusEffect(new StatusEffectInstance(StatusEffects.POISON, 60, 0));
                } else if (wid == 2 || wid == 9) {
                    e.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 30, 0));
                }
            }
        }
        if (wid == 3) {
            fireParticles(fx.world, center, fx.radius * 0.6f);
        }
        fx.world.spawnParticles(ParticleTypes.SWEEP_ATTACK, center.x, center.y, center.z, 4, 0.3, 0.3, 0.3, 0.0);
    }

    private static void finishProjectile(Fx fx, Vec3d pos) {
        fx.age = fx.maxAge;
        if (fx.hit) {
            // 命中时已在 spawnImpactDamage 播放冲击
            return;
        }
        // 撞地形：地形表面爆开
        int wid = MathHelper.clamp(fx.wid, 1, 16);
        addBurst(fx.world, wid, pos, Math.max(1.2f, fx.radius), 12);
    }

    // ====================================================================== Display 实体底层

    private static DisplayEntity.ItemDisplayEntity spawnDisplay(ServerWorld world, int cmd, double x, double y, double z,
                                                                 float scale, float yaw, float pitch,
                                                                 boolean billboard, float viewRange) {
        DisplayEntity.ItemDisplayEntity d = new DisplayEntity.ItemDisplayEntity(
                net.minecraft.entity.EntityType.ITEM_DISPLAY, world);
        d.setPosition(x, y, z);
        d.setYaw(yaw);
        d.setPitch(pitch);
        ItemStack stack = new ItemStack(Items.AMETHYST_SHARD);
        stack.getOrCreateNbt().putInt("CustomModelData", cmd);
        d.getStackReference(0).set(stack);
        applyDisplay(d, x, y, z, scale, yaw, pitch, billboard);
        d.addCommandTag(FX_TAG);
        world.spawnEntity(d);
        return d;
    }

    private static void applyDisplay(DisplayEntity.ItemDisplayEntity d, double x, double y, double z,
                                     float scale, float yaw, float pitch, boolean billboard) {
        applyDisplay(d, x, y, z, scale, scale, scale, yaw, pitch, billboard);
    }

    private static void applyDisplay(DisplayEntity.ItemDisplayEntity d, double x, double y, double z,
                                     float sx, float sy, float sz, float yaw, float pitch, boolean billboard) {
        applyDisplayEx(d, x, y, z, sx, sy, sz, yaw, pitch, billboard, 4.0f);
    }

    static void applyDisplayEx(DisplayEntity.ItemDisplayEntity d, double x, double y, double z,
                                       float sx, float sy, float sz, float yaw, float pitch, boolean billboard,
                                       float viewRange) {
        NbtCompound nbt = new NbtCompound();
        nbt.put("Pos", doubleList(x, y, z));
        // 关键：ItemDisplayEntity.readCustomDataFromNbt 会无条件用 nbt.item 覆盖物品栏，
        // 因此每次回写 NBT 都必须带上当前物品，否则展示物会被清成空气。
        ItemStack shown = d.getStackReference(0).get();
        if (!shown.isEmpty()) {
            nbt.put("item", shown.writeNbt(new NbtCompound()));
        }
        NbtCompound tr = new NbtCompound();
        tr.put("translation", floatList(0f, 0f, 0f));
        tr.put("left_rotation", floatList(0f, 0f, 0f, 1f));
        tr.put("right_rotation", floatList(0f, 0f, 0f, 1f));
        tr.put("scale", floatList(sx, sy, sz));
        nbt.put("transformation", tr);
        NbtCompound br = new NbtCompound();
        br.putInt("block", 15);
        br.putInt("sky", 15);
        nbt.put("brightness", br);
        nbt.putFloat("view_range", viewRange);
        nbt.putString("billboard", billboard ? "center" : "fixed");
        nbt.putFloat("shadow_radius", 0f);
        nbt.putFloat("shadow_strength", 0f);
        d.readNbt(nbt);
        d.setPosition(x, y, z);
        d.setYaw(yaw);
        d.setPitch(pitch);
    }

    // ====================================================================== v17 扩展：Boss 引擎 / 六翼天使专属特效

    /**
     * 生成 Boss 魂技 / Boss 模型重定位用的 item_display（包内可见，由 BossSkillManager 调用）。
     * 与普通玩家魂技特效不同：view_range 可控（Boss 巨兽需要更远可见），并附带自定义 tag。
     */
    static DisplayEntity.ItemDisplayEntity spawnBossDisplay(ServerWorld world, int cmd, Vec3d pos,
                                                             float sx, float sy, float sz, float yaw, float pitch,
                                                             boolean billboard, float viewRange, String... tags) {
        DisplayEntity.ItemDisplayEntity d = new DisplayEntity.ItemDisplayEntity(
                net.minecraft.entity.EntityType.ITEM_DISPLAY, world);
        d.setPosition(pos.x, pos.y, pos.z);
        d.setYaw(yaw);
        d.setPitch(pitch);
        ItemStack stack = new ItemStack(Items.AMETHYST_SHARD);
        stack.getOrCreateNbt().putInt("CustomModelData", cmd);
        d.getStackReference(0).set(stack);
        if (tags != null) {
            for (String tg : tags) {
                if (tg != null && !tg.isEmpty()) {
                    d.addCommandTag(tg);
                }
            }
        }
        applyDisplayEx(d, pos.x, pos.y, pos.z, sx, sy, sz, yaw, pitch, billboard, viewRange);
        world.spawnEntity(d);
        return d;
    }

    /** 每 tick 重定位 / 重设缩放（Boss 动作关键帧与 Boss 特效生命周期都走这里）。 */
    static void applyBossDisplay(DisplayEntity.ItemDisplayEntity d, double x, double y, double z,
                                 float sx, float sy, float sz, float yaw, float pitch,
                                 boolean billboard, float viewRange) {
        applyDisplayEx(d, x, y, z, sx, sy, sz, yaw, pitch, billboard, viewRange);
    }

    /** 用绝对 CMD 生成静态特效（六翼天使专属 5750 圣剑 / 5751 金羽）。 */
    private static void spawnRawFx(ServerWorld w, int cmd, Vec3d pos, float s0, float s1,
                                   float yaw, float pitch, boolean billboard, int life, float yawSpin) {
        float startYaw = billboard ? 0f : yaw;
        DisplayEntity.ItemDisplayEntity e = spawnDisplay(w, cmd, pos.x, pos.y, pos.z,
                s0, startYaw, billboard ? 0f : pitch, billboard, 1.0f);
        queueAdd(new Fx(w, e, FxType.STATIC, pos, life, s0, s1, startYaw, yawSpin, billboard, 0, 0f, 0f));
    }

    private static NbtList floatList(float... vals) {
        NbtList list = new NbtList();
        for (float v : vals) {
            list.add(NbtFloat.of(v));
        }
        return list;
    }

    private static NbtList doubleList(double... vals) {
        NbtList list = new NbtList();
        for (double v : vals) {
            list.add(net.minecraft.nbt.NbtDouble.of(v));
        }
        return list;
    }
}