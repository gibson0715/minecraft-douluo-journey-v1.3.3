package com.douluo.ui;

import net.minecraft.entity.Entity;
import net.minecraft.entity.ItemEntity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.attribute.EntityAttributeInstance;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.decoration.ArmorStandEntity;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * v17 Boss 专属动作 / 魂技演出引擎（服务端，多人联机可见）。
 *
 * 设计参考 Epic Fight 的「hitbox + 动作分段」与 Ars Nouveau / Iron's Spells 的「施法前摇 → 弹道/领域 → 命中爆发」
 * 结构，但完全用本模组的 item_display 模型体系 + 原生粒子/音效重建，风格与原著武魂一致：
 *   - 13 位 Boss 各 4 个专属魂技（名称、动作、特效颜色/模型、伤害形状、药水惩罚、音效全部不同）；
 *   - 动作：接管 Boss 模型（dl_boss_model_<key>）的跟随并在施法时按关键帧移动/抬升/前冲/旋转/俯仰；
 *   - 特效：资源包 CMD 5600+ 的 Boss 专属法阵/光环/斩击/光柱/地刺/能量珠/光束/法球与象形魂技（昊天锤、海神三叉戟、骨龙、蛛网…）；
 *   - 战斗：≤35% 血量进入狂暴（公告、冷却缩短、间隙缩短）；技能带前摇预警圈，可走位躲避。
 *   - 数据包只负责生成 Boss/模型与 armed 胜利状态机；旧 ability_<key> 通用脉冲已停用。
 */
public final class BossSkillManager {
    public static final String FX_TAG = "dl_boss_fx";
    private static final double ENGAGE = 34.0;
    private static final Box WORLD_BOX = new Box(-3.0E7, -128.0, -3.0E7, 3.0E7, 512.0, 3.0E7);
    private static final boolean DEBUG = Boolean.getBoolean("douluo.boss.debug");

    // 特效形状索引（与 gen_boss_fx.py 一致）
    private static final int SH_CIRCLE = 0, SH_RING = 1, SH_SLASH = 2, SH_ORB = 3, SH_BEAM = 4,
            SH_PILLAR = 5, SH_SPIKE = 6, SH_WAVE = 7, SH_SPECIAL = 8;

    // ====================================================================== 数据结构

    private static final class Pose {
        double fwd, side, up;
        float yaw, pitch;

        Pose set(double f, double s, double u, float yw, float pt) {
            this.fwd = f;
            this.side = s;
            this.up = u;
            this.yaw = yw;
            this.pitch = pt;
            return this;
        }
    }

    @FunctionalInterface
    private interface Motion {
        Pose at(Cast c, int t);
    }

    @FunctionalInterface
    private interface Effect {
        void tick(Cast c, int t);
    }

    private static final class SkillDef {
        final String name;
        final int cdTicks;
        final int total;
        final double minRange, maxRange;
        final boolean enrageOnly;
        Motion motion = (c, t) -> new Pose();
        Effect effect = (c, t) -> {
        };

        SkillDef(String name, double cdSec, int total, double minRange, double maxRange, boolean enrageOnly) {
            this.name = name;
            this.cdTicks = Math.max(20, Math.round((float) (cdSec * 20)));
            this.total = total;
            this.minRange = minRange;
            this.maxRange = maxRange;
            this.enrageOnly = enrageOnly;
        }

        SkillDef motion(Motion m) {
            this.motion = m;
            return this;
        }

        SkillDef effect(Effect e) {
            this.effect = e;
            return this;
        }
    }

    private static final class BossDef {
        final String key, title;
        final double dy;       // 模型相对 Boss 脚底的竖直偏移（与 spawn_<key>.mcfunction 一致）
        final float scale;     // 模型缩放（与 spawn_<key>.mcfunction 一致）
        final double size;     // 体型系数：动作位移倍率（巨兽 5.0，人形 1.0）
        final Formatting fmt;
        final float cr, cg, cb;
        final int baseCmd;
        final float castPitch;
        final List<SkillDef> skills = new ArrayList<>();

        BossDef(String key, String title, double dy, float scale, double size, Formatting fmt,
                int r, int g, int b, int baseCmd, float castPitch) {
            this.key = key;
            this.title = title;
            this.dy = dy;
            this.scale = scale;
            this.size = size;
            this.fmt = fmt;
            this.cr = r / 255f;
            this.cg = g / 255f;
            this.cb = b / 255f;
            this.baseCmd = baseCmd;
            this.castPitch = castPitch;
        }

        SkillDef add(SkillDef s) {
            skills.add(s);
            return s;
        }
    }

    private static final class Actor {
        final String key;
        final UUID bossId;
        final BossDef def;
        final int[] cds;
        ServerWorld world;
        DisplayEntity.ItemDisplayEntity model;
        LivingEntity target;
        Cast cast;
        int castTicks;
        int gap;
        int rot;
        int lastSkill = -1;
        boolean enraged;
        boolean phase2;
        boolean domainOn;
        int domFxCd;
        int domDmgCd;
        int scaleCd;
        int playerScale = 0; // v1.3.3：0 = 开场尚未锁定人数
        int scanCd;   // v21 性能：模型缺失时的重搜冷却
        int tgtCd;    // v21 性能：空闲态目标搜索节流

        float damageMul() {
            // v1.3.3 伤害预算：全体首领技能基数 ×0.55；二阶段 ×1.08、狂暴 ×1.10（旧值 1.15 / 1.20）
            float mul = skillDamageMul(key) * 0.55f;
            if (phase2) mul *= 1.08f;
            if (enraged) mul *= 1.10f;
            return mul;
        }

        Actor(String key, UUID id, BossDef def) {
            this.key = key;
            this.bossId = id;
            this.def = def;
            this.cds = new int[def.skills.size()];
        }
    }

    private static final class Delayed {
        final int due;
        final Runnable run;
        boolean done;

        Delayed(int due, Runnable run) {
            this.due = due;
            this.run = run;
        }
    }

    private static final class St {
        final StatusEffect effect;
        final int dur, amp;

        St(StatusEffect effect, int durTicks, int amp) {
            this.effect = effect;
            this.dur = durTicks;
            this.amp = amp;
        }
    }

    private static St st(StatusEffect e, double sec) {
        return new St(e, (int) Math.round(sec * 20), 0);
    }

    private static St st(StatusEffect e, double sec, int amp) {
        return new St(e, (int) Math.round(sec * 20), amp);
    }

    private static final Map<String, BossDef> DEFS = new LinkedHashMap<>();
    private static final Map<UUID, Actor> ACTORS = new HashMap<>();
    /** V1.3.1 唐门双 Boss（机关傀·墨问 / 冰火毒蛟）：技能仍由唐门数据包驱动，此处只叠加方案甲的三阶段/本命领域/多人血量。 */
    private static final Map<String, BossDef> AUX_DEFS = new HashMap<>();
    private static final Map<UUID, Actor> AUX_ACTORS = new HashMap<>();
    static {
        AUX_DEFS.put("tangmen_trial", new BossDef("tangmen_trial", "机关傀·墨问", 0.52, 1.05f, 1.0,
                Formatting.GOLD, 214, 182, 96, 5680, 0.8f));
        AUX_DEFS.put("garden_guardian", new BossDef("garden_guardian", "冰火毒蛟", 0.52, 1.35f, 2.0,
                Formatting.AQUA, 88, 200, 220, 5690, 0.8f));
    }
    private static final List<Bfx> FX = new ArrayList<>();

    // ====================================================================== 对外入口

    public static void tick(MinecraftServer server) {
        Set<String> active = new HashSet<>();
        // v19 性能根因修复：v18 的 `|| ACTORS.isEmpty()` 会让“场上没有 Boss 时”每 tick 对 5 个世界做 WORLD_BOX 全体 LivingEntity 扫描
        // （jstack 实测 37/39 样本卡死在 BossSkillManager.tick:216 → EntitySectionStorage.forEachSection，整服 2~7 tps、7~24 秒一冻）。
        // 现在：每 10 tick 只在“在线玩家周围 96 格盒子”里找带 dl_boss 标签的 Boss —— 没人的世界、远处区块一律不碰。
        boolean scan = server.getTicks() % 10 == 0;
        if (scan) {
            for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
                if (!(pl.getWorld() instanceof ServerWorld world)) {
                    continue;
                }
                List<LivingEntity> bosses;
                try {
                    bosses = world.getEntitiesByClass(LivingEntity.class, pl.getBoundingBox().expand(96.0, 48.0, 96.0),
                            e -> e.isAlive() && e.getCommandTags().contains("dl_boss"));
                } catch (Exception ex) {
                    continue;
                }
                for (LivingEntity boss : bosses) {
                    String key = keyOf(boss);
                    if (key == null) {
                        continue;
                    }
                    BossDef def = DEFS.get(key);
                    if (def == null) {
                        BossDef aux = AUX_DEFS.get(key);
                        if (aux != null) {
                            Actor aa = AUX_ACTORS.get(boss.getUuid());
                            if (aa == null) {
                                aa = new Actor(key, boss.getUuid(), aux);
                                AUX_ACTORS.put(boss.getUuid(), aa);
                            }
                            aa.world = world;
                        }
                        continue;
                    }
                    Actor a = ACTORS.get(boss.getUuid());
                    if (a == null) {
                        a = new Actor(key, boss.getUuid(), def);
                        ACTORS.put(boss.getUuid(), a);
                    }
                    a.world = world;
                }
            }
            // 清理已消失 Boss 的运行时状态
            Iterator<Map.Entry<UUID, Actor>> ai = ACTORS.entrySet().iterator();
            while (ai.hasNext()) {
                Map.Entry<UUID, Actor> en = ai.next();
                Actor a = en.getValue();
                ServerWorld aw = a.world;
                if (aw == null) {
                    ai.remove();
                    continue;
                }
                Entity e = aw.getEntity(en.getKey());
                if (e == null || !e.isAlive()) {
                    ai.remove();
                }
            }
            Iterator<Map.Entry<UUID, Actor>> axi = AUX_ACTORS.entrySet().iterator();
            while (axi.hasNext()) {
                Map.Entry<UUID, Actor> en = axi.next();
                Actor a = en.getValue();
                ServerWorld aw = a.world;
                if (aw == null) {
                    axi.remove();
                    continue;
                }
                Entity e = aw.getEntity(en.getKey());
                if (e == null || !e.isAlive()) {
                    axi.remove();
                }
            }
        }
        // 每 tick 只驱动已登记的 Boss（不再每 tick 遍历全维度实体）
        for (Actor a : AUX_ACTORS.values()) {
            ServerWorld w = a.world;
            if (w == null) {
                continue;
            }
            Entity e = w.getEntity(a.bossId);
            if (!(e instanceof LivingEntity boss) || !boss.isAlive()) {
                continue;
            }
            try {
                tickAuxBoss(w, boss, a, a.def);
            } catch (Exception ex) {
                if (DEBUG) {
                    System.out.println("[dl-boss] aux tick error " + a.key + ": " + ex);
                }
            }
        }
        for (Actor a : ACTORS.values()) {
            ServerWorld w = a.world;
            if (w == null) {
                continue;
            }
            Entity e = w.getEntity(a.bossId);
            if (!(e instanceof LivingEntity boss) || !boss.isAlive()) {
                continue;
            }
            active.add(w.getRegistryKey().getValue() + "|" + a.key);
            try {
                tickBoss(w, boss, a, a.def);
            } catch (Exception ex) {
                if (DEBUG) {
                    System.out.println("[dl-boss] tick error " + a.key + ": " + ex);
                }
            }
        }
        // Boss 特效生命周期
        Iterator<Bfx> it = FX.iterator();
        while (it.hasNext()) {
            Bfx f = it.next();
            if (!active.contains(f.worldKey + "|" + f.key) || f.e.isRemoved() || f.age >= f.life) {
                if (!f.e.isRemoved()) {
                    f.e.discard();
                }
                it.remove();
                continue;
            }
            f.age++;
            try {
                f.update();
            } catch (Exception ignored) {
            }
        }
        while (FX.size() > 420) {
            Bfx f = FX.remove(0);
            if (!f.e.isRemoved()) {
                f.e.discard();
            }
        }
        // v19：每 20 tick 做一次“孤儿清扫”（只扫在线玩家周围 96 格盒子，不再遍历 5 个世界全部实体段）：
        //   1) 读档/崩服后残留的 dl_boss_fx（不在 FX 列表里）→ 清掉；
        //   2) 任何不在活着的 Boss（dl_boss，24 格内）身边的 dl_boss_model → 清掉。
        //   比比东的教皇模型（新编号 4188）只有 spawn_bi_dong / do_bi_dong 两处合法生成点，正常情况下始终贴着 Boss；
        //   这条守卫保证任何异常路径残留/复制出来的教皇模型最多存在 1 秒，不可能成群停留。
        // v21 性能：孤儿清扫从每 20 tick 降为每 100 tick（5 秒）一次
        if (server.getTicks() % 100 == 0) {
            sweepOrphanFx(server);
            sweepOrphanBossModels(server);
        }
    }

    private static void sweepOrphanFx(MinecraftServer server) {
        Set<UUID> live = new HashSet<>();
        for (Bfx f : FX) {
            if (f.e != null && !f.e.isRemoved()) {
                live.add(f.e.getUuid());
            }
        }
        for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
            if (!(pl.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            try {
                List<DisplayEntity.ItemDisplayEntity> list = world.getEntitiesByClass(DisplayEntity.ItemDisplayEntity.class,
                        pl.getBoundingBox().expand(96.0, 48.0, 96.0), e -> e.getCommandTags().contains(FX_TAG));
                for (DisplayEntity.ItemDisplayEntity e : list) {
                    if (!live.contains(e.getUuid())) {
                        e.discard();
                    }
                }
            } catch (Exception ignored) {
            }
        }
    }

    private static void sweepOrphanBossModels(MinecraftServer server) {
        for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
            if (!(pl.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            try {
                List<DisplayEntity.ItemDisplayEntity> models = world.getEntitiesByClass(
                        DisplayEntity.ItemDisplayEntity.class, pl.getBoundingBox().expand(96.0, 48.0, 96.0),
                        e -> e.getCommandTags().contains("dl_boss_model"));
                if (models.isEmpty()) {
                    continue;
                }
                List<LivingEntity> bosses = world.getEntitiesByClass(LivingEntity.class,
                        pl.getBoundingBox().expand(128.0, 64.0, 128.0),
                        e -> e.isAlive() && e.getCommandTags().contains("dl_boss"));
                for (DisplayEntity.ItemDisplayEntity m : models) {
                    boolean anchored = false;
                    for (LivingEntity b : bosses) {
                        if (b.squaredDistanceTo(m) <= 24.0 * 24.0) {
                            anchored = true;
                            break;
                        }
                    }
                    if (!anchored) {
                        m.discard();
                    }
                }
            } catch (Exception ignored) {
            }
        }
    }

    public static void clearAll(MinecraftServer server) {
        ACTORS.clear();
        AUX_ACTORS.clear();
        for (Bfx f : FX) {
            if (!f.e.isRemoved()) {
                f.e.discard();
            }
        }
        FX.clear();
        for (ServerWorld world : server.getWorlds()) {
            try {
                List<? extends Entity> list = world.getEntitiesByType(net.minecraft.entity.EntityType.ITEM_DISPLAY,
                        e -> e.getCommandTags().contains(FX_TAG));
                for (Entity e : list) {
                    e.discard();
                }
            } catch (Exception ignored) {
            }
        }
    }

    public static String describe() {
        StringBuilder sb = new StringBuilder();
        for (BossDef d : DEFS.values()) {
            sb.append(d.key).append("=").append(d.title).append("(").append(d.skills.size()).append("):");
            for (SkillDef s : d.skills) {
                sb.append(" ").append(s.name).append("/").append(s.total).append("t");
            }
            sb.append("\n");
        }
        return sb.toString();
    }

    // ====================================================================== Boss 主循环

    private static String keyOf(LivingEntity boss) {
        for (String tag : boss.getCommandTags()) {
            if (tag.startsWith("dl_boss_")) {
                String key = tag.substring(8);
                if (DEFS.containsKey(key) || AUX_DEFS.containsKey(key)) {
                    return key;
                }
            }
        }
        return null;
    }

    private static DisplayEntity.ItemDisplayEntity findModel(ServerWorld w, LivingEntity boss, String key) {
        String tag = "dl_boss_model_" + key;
        List<DisplayEntity.ItemDisplayEntity> list = w.getEntitiesByClass(DisplayEntity.ItemDisplayEntity.class,
                boss.getBoundingBox().expand(64.0, 40.0, 64.0), d -> d.getCommandTags().contains(tag));
        DisplayEntity.ItemDisplayEntity best = null;
        double bd = Double.MAX_VALUE;
        for (DisplayEntity.ItemDisplayEntity d : list) {
            double dd = d.squaredDistanceTo(boss);
            if (dd < bd) {
                bd = dd;
                best = d;
            }
        }
        return best;
    }

    private static void refreshModel(ServerWorld w, LivingEntity boss, Actor a, BossDef def) {
        if (a.scanCd > 0) {
            a.scanCd--;
        }
        if ((a.model == null || a.model.isRemoved() || a.model.getWorld() != w) && a.scanCd <= 0) {
            a.model = findModel(w, boss, def.key);
            a.scanCd = 40; // v21 性能：模型缺失时每 40 tick 才重新搜索一次，避免每 tick 一次 64 格 ItemDisplay 扫描
        }
    }

    /** V1.3.1：唐门双 Boss 的方案甲叠加（血量随人数、领域、60% 二阶段、35% 狂暴）。不接管其数据包技能/模型动作。 */
    private static void tickAuxBoss(ServerWorld w, LivingEntity boss, Actor a, BossDef def) {
        refreshModel(w, boss, a, def);
        if(BossBattle.drive(boss,def.key,a.model))return;
        tickMultiScale(w, boss, a);
        if (a.target != null && (!a.target.isAlive() || a.target.getWorld() != w || a.target.distanceTo(boss) > 72.0)) {
            a.target = null;
        }
        if (a.target == null) {
            if (a.tgtCd > 0) {
                a.tgtCd--;
                return;
            }
            a.target = findTarget(w, boss);
            a.tgtCd = 10;
        }
        if (a.target != null && a.target.squaredDistanceTo(boss) <= (ENGAGE + 6.0) * (ENGAGE + 6.0)) {
            tickDomain(w, boss, a, def);
        }
        if (!a.phase2 && boss.getMaxHealth() > 0f && boss.getHealth() <= boss.getMaxHealth() * 0.60f) {
            a.phase2 = true;
            DomainDef dm = domainOf(def.key);
            for (ServerPlayerEntity sp : nearPlayers(w, boss.getPos(), 48.0)) {
                sp.sendMessage(Text.literal("『" + def.title + "』进入第二阶段 · " + dm.name + "强化！")
                        .formatted(Formatting.GOLD, Formatting.BOLD), true);
            }
            playSnd(w, boss.getPos(), "entity.ravager.roar", 1.3f, 0.82f);
            playSnd(w, boss.getPos(), "douluo:skill_cast", 1.0f, 0.72f);
            fxGround(w, def.key, def.baseCmd + SH_CIRCLE, groundAt(w, boss.getPos()),
                    0.9f * (float) def.size, 2.2f * (float) def.size, 30, 16f, 48f);
        }
        if (!a.enraged && boss.getMaxHealth() > 0f && boss.getHealth() <= boss.getMaxHealth() * 0.35f) {
            a.enraged = true;
            for (ServerPlayerEntity sp : nearPlayers(w, boss.getPos(), 48.0)) {
                sp.sendMessage(Text.literal("『" + def.title + "』被激怒了 · 进入狂暴！")
                        .formatted(Formatting.DARK_RED, Formatting.BOLD), true);
            }
            playSnd(w, boss.getPos(), "entity.ravager.roar", 1.6f, 0.62f);
            playSnd(w, boss.getPos(), "douluo:skill_cast", 1.2f, 0.5f);
            fxGround(w, def.key, def.baseCmd + SH_CIRCLE, groundAt(w, boss.getPos()), 2.0f * (float) def.size,
                    2.6f * (float) def.size, 28, 12f, 48f);
            fxGround(w, def.key, def.baseCmd + SH_RING, groundAt(w, boss.getPos()), 1.2f * (float) def.size,
                    3.4f * (float) def.size, 26, -22f, 48f);
        }
    }

    private static void tickBoss(ServerWorld w, LivingEntity boss, Actor a, BossDef def) {
        refreshModel(w, boss, a, def);
        for (int i = 0; i < a.cds.length; i++) {
            if (a.cds[i] > 0) {
                a.cds[i]--;
            }
        }
        if(BossBattle.drive(boss,def.key,a.model)){applyIdle(a,boss,def);return;}
        tickMultiScale(w, boss, a);
        boolean hasTarget = a.target != null && a.target.isAlive() && a.target.getWorld() == w
                && a.target.distanceTo(boss) <= 72.0;
        if (!hasTarget) {
            a.domainOn = false;
        } else if (a.target.squaredDistanceTo(boss) <= (ENGAGE + 6.0) * (ENGAGE + 6.0)) {
            tickDomain(w, boss, a, def);
        }
        // 二阶段（60% 生命）：本命领域强化，技能伤害 +15%，冷却缩短 15%
        if (!a.phase2 && a.cast == null && boss.getMaxHealth() > 0f
                && boss.getHealth() <= boss.getMaxHealth() * 0.60f) {
            a.phase2 = true;
            DomainDef dm = domainOf(def.key);
            for (ServerPlayerEntity sp : nearPlayers(w, boss.getPos(), 48.0)) {
                sp.sendMessage(Text.literal("『" + def.title + "』进入第二阶段 · " + dm.name + "强化！")
                        .formatted(Formatting.GOLD, Formatting.BOLD), true);
            }
            playSnd(w, boss.getPos(), "entity.ravager.roar", 1.3f, 0.82f);
            playSnd(w, boss.getPos(), "douluo:skill_cast", 1.0f, 0.72f);
            fxGround(w, def.key, def.baseCmd + SH_CIRCLE, groundAt(w, boss.getPos()),
                    0.9f * (float) def.size, 2.2f * (float) def.size, 30, 16f, 48f);
        }
        // 狂暴阶段（35% 生命）：技能伤害再 +20%，冷却与施法间隔进一步缩短
        if (!a.enraged && a.cast == null && boss.getMaxHealth() > 0f
                && boss.getHealth() <= boss.getMaxHealth() * 0.35f) {
            a.enraged = true;
            for (ServerPlayerEntity sp : nearPlayers(w, boss.getPos(), 48.0)) {
                sp.sendMessage(Text.literal("『" + def.title + "』被激怒了 · 进入狂暴！")
                        .formatted(Formatting.DARK_RED, Formatting.BOLD), true);
            }
            playSnd(w, boss.getPos(), "entity.ravager.roar", 1.6f, 0.62f);
            playSnd(w, boss.getPos(), "douluo:skill_cast", 1.2f, 0.5f);
            fxGround(w, def.key, def.baseCmd + SH_CIRCLE, groundAt(w, boss.getPos()), 2.0f * (float) def.size,
                    2.6f * (float) def.size, 28, 12f, 48f);
            fxGround(w, def.key, def.baseCmd + SH_RING, groundAt(w, boss.getPos()), 1.2f * (float) def.size,
                    3.4f * (float) def.size, 26, -22f, 48f);
        }

        if (a.cast != null) {
            Cast c = a.cast;
            if (a.target == null || !a.target.isAlive() || a.target.getWorld() != w
                    || a.target.distanceTo(boss) > 72.0) {
                a.cast = null;
                applyIdle(a, boss, def);
                return;
            }
            int t = a.castTicks;
            if (!c.begun) {
                c.begun = true;
                c.onBegin();
            }
            if (t < c.total) {
                c.now = t;
                try {
                    c.skill.effect.tick(c, t);
                } catch (Exception ex) {
                    if (DEBUG) {
                        System.out.println("[dl-boss] effect error " + def.key + "/" + c.skill.name + " t=" + t + ": " + ex);
                    }
                }
                try {
                    c.processDelayed(t);
                } catch (Exception ignored) {
                }
                if (a.model != null) {
                    applyPose(c, c.skill.motion.at(c, t));
                }
                a.castTicks++;
            }
            if (a.castTicks >= c.total) {
                a.cast = null;
                a.cds[c.skillIdx] = Math.round(c.skill.cdTicks * (a.enraged ? 0.72f : a.phase2 ? 0.85f : 1f));
                a.gap = a.enraged ? 6 : a.phase2 ? 10 : 14;
                if (DEBUG) {
                    System.out.println("[dl-boss] " + def.key + " finish " + c.skill.name);
                }
            }
            return;
        }

        // v21 性能：空闲态目标搜索从「每 tick 两次方圆扫描」降为「每 10 tick 一次」（目标死亡/换维度立即重搜）
        boolean needTarget = a.target == null || !a.target.isAlive() || a.target.getWorld() != w;
        if (!needTarget) {
            if (a.tgtCd > 0) {
                a.tgtCd--;
            } else {
                needTarget = true;
            }
        }
        if (needTarget) {
            a.target = findTarget(w, boss);
            a.tgtCd = 10;
        }
        applyIdle(a, boss, def);
        if (a.gap > 0) {
            a.gap--;
            return;
        }
        if (a.target == null) {
            return;
        }
        double dist = Math.hypot(a.target.getX() - boss.getX(), a.target.getZ() - boss.getZ());
        List<Integer> ready = new ArrayList<>();
        for (int i = 0; i < def.skills.size(); i++) {
            SkillDef s = def.skills.get(i);
            if (a.cds[i] > 0 || dist > s.maxRange || dist < s.minRange) {
                continue;
            }
            if (s.enrageOnly && !a.enraged) {
                continue;
            }
            ready.add(i);
        }
        if (ready.isEmpty()) {
            return;
        }
        int pick = ready.get((a.rot + boss.getId()) % ready.size());
        if (ready.size() > 1 && pick == a.lastSkill) {
            pick = ready.get((ready.indexOf(pick) + 1) % ready.size());
        }
        a.rot++;
        a.lastSkill = pick;
        a.cast = new Cast(a, def, pick, w, boss, a.target);
        a.castTicks = 0;
        if (DEBUG) {
            System.out.println("[dl-boss] " + def.key + " begin " + def.skills.get(pick).name + " dist=" + Math.round(dist));
        }
    }

    private static LivingEntity findTarget(ServerWorld w, LivingEntity boss) {
        List<ServerPlayerEntity> ps = w.getEntitiesByClass(ServerPlayerEntity.class,
                boss.getBoundingBox().expand(ENGAGE, 16.0, ENGAGE), sp -> sp.isAlive() && !sp.isSpectator() && !sp.isCreative());
        ServerPlayerEntity best = null;
        double bd = ENGAGE * ENGAGE;
        for (ServerPlayerEntity sp : ps) {
            double d = sp.squaredDistanceTo(boss);
            if (d < bd) {
                bd = d;
                best = sp;
            }
        }
        if (best != null) {
            return best;
        }
        List<LivingEntity> ds = w.getEntitiesByClass(LivingEntity.class, boss.getBoundingBox().expand(ENGAGE, 16.0, ENGAGE),
                e -> e != boss && e.isAlive() && e.getCommandTags().contains("dl_target_dummy"));
        LivingEntity bd2 = null;
        bd = ENGAGE * ENGAGE;
        for (LivingEntity e : ds) {
            double d = e.squaredDistanceTo(boss);
            if (d < bd) {
                bd = d;
                bd2 = e;
            }
        }
        return bd2;
    }

    private static List<ServerPlayerEntity> nearPlayers(ServerWorld w, Vec3d p, double r) {
        return w.getEntitiesByClass(ServerPlayerEntity.class, new Box(p, p).expand(r),
                sp -> sp.isAlive() && !sp.isSpectator());
    }

    private static Vec3d groundAt(ServerWorld w, Vec3d p) {
        return new Vec3d(p.x, groundY(w, p), p.z);
    }

    static double groundY(ServerWorld w, Vec3d p) {
        int bx = MathHelper.floor(p.x);
        int by = MathHelper.floor(p.y + 0.6);
        int bz = MathHelper.floor(p.z);
        BlockPos.Mutable m = new BlockPos.Mutable(bx, by, bz);
        for (int i = 0; i < 16; i++) {
            if (!w.getBlockState(m).isAir()) {
                return m.getY() + 1.0;
            }
            m.move(0, -1, 0);
        }
        return p.y;
    }

    private static void applyIdle(Actor a, LivingEntity boss, BossDef def) {
        if (a.model == null || a.model.isRemoved()) {
            return;
        }
        Vec3d base = boss.getPos();
        SkillFxManager.applyBossDisplay(a.model, base.x, base.y + def.dy, base.z, def.scale, def.scale, def.scale,
                boss.getYaw(), 0f, false, 64f);
    }

    private static void applyPose(Cast c, Pose pose) {
        DisplayEntity.ItemDisplayEntity m = c.actor.model;
        if (m == null || m.isRemoved()) {
            return;
        }
        // v26：以施法瞬间的 origin 为基准（巨型 Boss 的载体在施法期间会跟着模型位移，不能再用 boss.getPos() 叠加）
        Vec3d base = c.origin;
        Vec3d p = base.add(c.fwd.multiply(pose.fwd)).add(c.right.multiply(pose.side)).add(0, pose.up, 0);
        SkillFxManager.applyBossDisplay(m, p.x, p.y, p.z, c.def.scale, c.def.scale, c.def.scale,
                c.yaw + pose.yaw, pose.pitch, false, 64f);
        // v26：泰坦巨猿 / 天青牛蟒等大型 Boss 的前扑 · 冲撞 · 腾跃位移可达 5~26 格（人形 Boss 也有 1~2 格）。
        // 让承伤用的碰撞箱（隐形载体）跟着可见模型一起冲/跃/落地：玩家砍到的就是眼前那只 Boss，
        // 不再出现“模型扑出去、实体还留在原地”的穿模/打不着问题；落地高度按落点地面修正。
        // （所有动作关键帧在收招阶段都会回到 origin，所以载体不会漂移，只是“扑出去→收回来”。）
        double gy = groundY(c.w, new Vec3d(p.x, base.y, p.z));
        double ny = MathHelper.clamp(gy, base.y - 6.0, base.y + 6.0);
        c.boss.refreshPositionAndAngles(p.x, ny, p.z, c.boss.getYaw(), 0f);
        c.boss.setHeadYaw(c.boss.getYaw());
        c.boss.setBodyYaw(c.boss.getYaw());
    }

    // ====================================================================== 施法上下文

    private static final class Cast {
        final Actor actor;
        final BossDef def;
        final SkillDef skill;
        final int skillIdx;
        final ServerWorld w;
        final LivingEntity boss;
        final LivingEntity target;
        final Vec3d origin;
        final float yaw;
        final Vec3d fwd;
        final Vec3d right;
        final int total;
        final int base;
        final double tf, ts;
        int now = 0;
        boolean begun = false;
        final List<Delayed> delayed = new ArrayList<>();

        Cast(Actor actor, BossDef def, int skillIdx, ServerWorld w, LivingEntity boss, LivingEntity target) {
            this.actor = actor;
            this.def = def;
            this.skillIdx = skillIdx;
            this.skill = def.skills.get(skillIdx);
            this.w = w;
            this.boss = boss;
            this.target = target;
            this.origin = boss.getPos();
            this.yaw = yawTo(origin, target.getPos());
            double rad = Math.toRadians(yaw);
            this.fwd = new Vec3d(-Math.sin(rad), 0, Math.cos(rad));
            this.right = new Vec3d(-fwd.z, 0, fwd.x);
            this.total = skill.total;
            this.base = def.baseCmd;
            Vec3d delta = target.getPos().subtract(origin);
            this.tf = delta.dotProduct(fwd);
            this.ts = delta.dotProduct(right);
        }

        double S(double v) {
            return v * def.size;
        }

        void onBegin() {
            Text msg = Text.literal("『" + def.title + "』").formatted(def.fmt, Formatting.BOLD)
                    .append(Text.literal(" " + skill.name).formatted(Formatting.WHITE, Formatting.BOLD));
            for (ServerPlayerEntity sp : nearPlayers(w, origin, 48.0)) {
                sp.sendMessage(msg, true);
            }
            snd("douluo:skill_cast", 1.05f, def.castPitch);
        }

        void at(int delay, Runnable r) {
            delayed.add(new Delayed(now + delay, r));
        }

        void processDelayed(int t) {
            for (Delayed d : delayed) {
                if (!d.done && t >= d.due) {
                    d.done = true;
                    d.run.run();
                }
            }
        }

        // ---------- 位置/实体辅助
        Vec3d point(double f, double s, double u) {
            return origin.add(fwd.multiply(f)).add(right.multiply(s)).add(0, u, 0);
        }

        Vec3d gOrigin() {
            return groundAt(w, origin);
        }

        Vec3d gTarget() {
            return groundAt(w, target.getPos());
        }

        double dist() {
            return Math.hypot(target.getX() - origin.x, target.getZ() - origin.z);
        }

        Vec3d eye() {
            return origin.add(0, Math.max(1.2, boss.getHeight() * 0.72), 0);
        }

        // ---------- 音效/粒子
        void snd(String id, float vol, float pitch) {
            playSnd(w, origin, id, vol, pitch);
        }

        void sndAt(Vec3d p, String id, float vol, float pitch) {
            playSnd(w, p, id, vol, pitch);
        }

        void pt(ParticleEffect eff, Vec3d p, int count, double spread) {
            w.spawnParticles(eff, p.x, p.y, p.z, count, spread, spread * 0.6, spread, 0.05);
        }

        void dust(Vec3d p, int count, double spread, float scale) {
            w.spawnParticles(new DustParticleEffect(new Vector3f(def.cr, def.cg, def.cb), scale),
                    p.x, p.y, p.z, count, spread, spread * 0.6, spread, 0.03);
        }

        // ---------- 特效（尺寸按 Boss 体型系数放大：巨兽的斩光/地刺/光柱更大）
        float arcF() {
            return 0.6f + 0.4f * (float) def.size;
        }

        float dimF() {
            return 0.55f + 0.45f * (float) def.size;
        }

        void ground(int shape, Vec3d pos, float r0, float r1, int life, float spin) {
            fxGround(w, def.key, base + shape, pos, r0 * 2f, r1 * 2f, life, spin, 48f);
        }

        void arc(int shape, Vec3d pos, float s0, float s1, int life, float spin) {
            float f = arcF();
            fxArc(w, def.key, base + shape, pos, s0 * f, s1 * f, life, spin, 48f);
        }

        void circle(Vec3d g, double radius, int life) {
            ground(SH_CIRCLE, g, (float) radius * 0.35f, (float) radius, life, 5f);
        }

        void ringBurst(Vec3d g, double r0, double r1, int life, float spin) {
            ground(SH_RING, g, (float) r0, (float) r1, life, spin);
        }

        void slashFx(Vec3d pos, float s0, float s1, int life, float spin) {
            arc(SH_SLASH, pos, s0, s1, life, spin);
        }

        void specialArc(Vec3d pos, float s0, float s1, int life, float spin) {
            arc(SH_SPECIAL, pos, s0, s1, life, spin);
        }

        void specialGround(Vec3d pos, float r0, float r1, int life, float spin) {
            ground(SH_SPECIAL, pos, r0, r1, life, spin);
        }

        void beamFx(Vec3d a, Vec3d b, float thick, int life) {
            fxBeam(w, def.key, base + SH_BEAM, a, b, thick * (0.8f + 0.22f * (float) def.size), life);
        }

        void pillarFx(Vec3d g, float width, float height, int life) {
            float f = dimF();
            fxPillar(w, def.key, base + SH_PILLAR, g, width * f, height * f, life);
        }

        void spikeFx(Vec3d g, float yw, float width, float height, int life) {
            float f = dimF();
            fxSpike(w, def.key, base + SH_SPIKE, g, yw, width * f, height * f, life);
        }

        void waveFx(Vec3d from, float yw, float width, float height, int life, Vec3d vel) {
            float f = dimF();
            fxWave(w, def.key, base + SH_WAVE, from, yw, width * f, height * f, life, vel);
        }

        void orbFx(Vec3d pos, Vec3d vel, float s0, float s1, int life, double grav) {
            float f = 0.7f + 0.3f * (float) def.size;
            fxOrb(w, def.key, base + SH_ORB, pos, vel, s0 * f, s1 * f, life, grav);
        }

        void orbitFx(int shape, Vec3d center, double radius, double height, float scale, int life,
                     double a0, double speed, int count) {
            float f = 0.7f + 0.3f * (float) def.size;
            for (int i = 0; i < count; i++) {
                fxOrbit(w, def.key, base + shape, center, radius, height, scale * f, life,
                        a0 + i * Math.PI * 2.0 / count, speed);
            }
        }

        void telegraph(Vec3d g, double radius, int life) {
            ground(SH_CIRCLE, g, (float) radius * 0.4f, (float) radius, life, 4f);
            ground(SH_RING, g, (float) radius * 0.45f, (float) radius * 1.06f, life, -16f);
        }

        // ---------- 伤害判定（魔法伤害用 magic()，物理伤害用 mobAttack(boss) 以正确归属击杀）
        void hitCircle(Vec3d center, double radius, float dmg, boolean magic, double knock, double up, St... sts) {
            net.minecraft.entity.damage.DamageSource s = magic ? w.getDamageSources().magic() : w.getDamageSources().mobAttack(boss);
            Box box = new Box(center.x - radius - 1.5, center.y - 4.0, center.z - radius - 1.5,
                    center.x + radius + 1.5, center.y + 4.5, center.z + radius + 1.5);
            for (LivingEntity v : w.getEntitiesByClass(LivingEntity.class, box, BossSkillManager::isVictim)) {
                Vec3d vp = v.getPos();
                if (Math.hypot(vp.x - center.x, vp.z - center.z) > radius + 0.6 || Math.abs(vp.y - center.y) > 4.2) {
                    continue;
                }
                hurt(v, s, dmg, sts);
                if (knock > 0) {
                    Vec3d d = new Vec3d(vp.x - center.x, 0, vp.z - center.z);
                    d = d.lengthSquared() < 0.04 ? fwd : d.normalize();
                    v.addVelocity(d.x * knock, up, d.z * knock);
                    v.velocityModified = true;
                } else if (up > 0) {
                    v.addVelocity(0, up, 0);
                    v.velocityModified = true;
                }
            }
        }

        void hitSector(float yw, double halfAngle, double radius, float dmg, boolean magic, double knock, double up, St... sts) {
            net.minecraft.entity.damage.DamageSource s = magic ? w.getDamageSources().magic() : w.getDamageSources().mobAttack(boss);
            Vec3d center = gOrigin();
            Box box = new Box(center.x - radius - 1.5, center.y - 4.0, center.z - radius - 1.5,
                    center.x + radius + 1.5, center.y + 4.5, center.z + radius + 1.5);
            for (LivingEntity v : w.getEntitiesByClass(LivingEntity.class, box, BossSkillManager::isVictim)) {
                Vec3d vp = v.getPos();
                double dd = Math.hypot(vp.x - center.x, vp.z - center.z);
                if (dd > radius + 0.6 || Math.abs(vp.y - center.y) > 4.2) {
                    continue;
                }
                if (dd > 1.6) {
                    float vy = yawTo(center, vp);
                    if (Math.abs(angleDiff(vy, yw)) > halfAngle) {
                        continue;
                    }
                }
                hurt(v, s, dmg, sts);
                if (knock > 0) {
                    Vec3d d = new Vec3d(vp.x - center.x, 0, vp.z - center.z);
                    d = d.lengthSquared() < 0.04 ? fwd : d.normalize();
                    v.addVelocity(d.x * knock, up, d.z * knock);
                    v.velocityModified = true;
                } else if (up > 0) {
                    v.addVelocity(0, up, 0);
                    v.velocityModified = true;
                }
            }
        }

        void hitLine(Vec3d a, Vec3d b, double width, float dmg, boolean magic, double knock, double up, St... sts) {
            net.minecraft.entity.damage.DamageSource s = magic ? w.getDamageSources().magic() : w.getDamageSources().mobAttack(boss);
            Box box = new Box(a, b).expand(width + 2.0, 3.0, width + 2.0);
            Vec3d dir = b.subtract(a);
            dir = new Vec3d(dir.x, 0, dir.z);
            dir = dir.lengthSquared() < 1e-4 ? fwd : dir.normalize();
            for (LivingEntity v : w.getEntitiesByClass(LivingEntity.class, box, BossSkillManager::isVictim)) {
                Vec3d vp = v.getPos();
                if (Math.abs(vp.y - a.y) > 4.2) {
                    continue;
                }
                double dd = distToSegment2D(new Vec3d(vp.x, a.y, vp.z), new Vec3d(a.x, a.y, a.z), new Vec3d(b.x, a.y, b.z));
                if (dd > width * 0.5 + 0.7) {
                    continue;
                }
                hurt(v, s, dmg, sts);
                if (knock > 0 || up > 0) {
                    v.addVelocity(dir.x * knock, up, dir.z * knock);
                    v.velocityModified = true;
                }
            }
        }

        private void hurt(LivingEntity v, net.minecraft.entity.damage.DamageSource s, float dmg, St... sts) {
            float mul = this.actor == null ? skillDamageMul(def.key) : this.actor.damageMul();
            v.damage(s, dmg * mul);
            if (sts != null) {
                for (St e : sts) {
                    if (e != null) {
                        v.addStatusEffect(new StatusEffectInstance(e.effect, e.dur, e.amp, false, true, true));
                    }
                }
            }
        }

        void selfBuff(double sec, int amp, StatusEffect... effects) {
            for (StatusEffect e : effects) {
                boss.addStatusEffect(new StatusEffectInstance(e, (int) Math.round(sec * 20), amp, false, true, true));
            }
        }
    }

    // v1.3.1 原著梯度：按魂力门槛拉开 Boss 强度（二明 80，大明 82，冰帝 86，深海魔鲸王 90 级档远强于双兽）
    private static final Map<String, Float> SKILL_DMG_MUL = Map.ofEntries(
            Map.entry("hu_lie_na", 1.15f), Map.entry("xie_yue", 1.15f),
            Map.entry("yan", 1.25f), Map.entry("tang_san", 1.30f),
            Map.entry("gu_rong", 1.45f), Map.entry("tang_hao", 1.55f),
            Map.entry("bo_sai_xi", 1.65f), Map.entry("bi_dong", 1.75f),
            Map.entry("tang_chen", 1.85f), Map.entry("ice_scorpion", 1.90f),
            Map.entry("titan_ape", 1.95f), Map.entry("azure_bull_python", 2.00f),
            Map.entry("deep_sea_whale", 2.20f),
            Map.entry("tangmen_trial", 1.55f), Map.entry("garden_guardian", 1.65f));

    private record DomainDef(String name, double radius, StatusEffect effect, int amp, float dmg) {
    }

    private static final Map<String, DomainDef> DOMAINS = Map.ofEntries(
            Map.entry("hu_lie_na", new DomainDef("妖狐魅域", 24.0, StatusEffects.WEAKNESS, 0, 1.2f)),
            Map.entry("xie_yue", new DomainDef("血月刃域", 24.0, StatusEffects.SLOWNESS, 0, 1.2f)),
            Map.entry("yan", new DomainDef("熔岩火域", 24.0, StatusEffects.WEAKNESS, 0, 2.2f)),
            Map.entry("tang_san", new DomainDef("蓝银领域", 26.0, StatusEffects.POISON, 0, 1.8f)),
            Map.entry("gu_rong", new DomainDef("骨龙噬域", 28.0, StatusEffects.WEAKNESS, 0, 2.6f)),
            Map.entry("tang_hao", new DomainDef("昊天神威", 28.0, StatusEffects.SLOWNESS, 0, 3.0f)),
            Map.entry("bo_sai_xi", new DomainDef("海神领域", 30.0, StatusEffects.SLOWNESS, 1, 3.8f)),
            Map.entry("bi_dong", new DomainDef("罗刹魔域", 30.0, StatusEffects.WEAKNESS, 1, 4.2f)),
            Map.entry("tang_chen", new DomainDef("修罗杀域", 32.0, StatusEffects.WEAKNESS, 1, 4.5f)),
            Map.entry("ice_scorpion", new DomainDef("冰碧绝域", 32.0, StatusEffects.SLOWNESS, 1, 4.4f)),
            Map.entry("titan_ape", new DomainDef("泰坦重力域", 36.0, StatusEffects.SLOWNESS, 1, 4.8f)),
            Map.entry("azure_bull_python", new DomainDef("天青瘴域", 36.0, StatusEffects.POISON, 0, 5.0f)),
            Map.entry("deep_sea_whale", new DomainDef("深海噬海领域", 38.0, StatusEffects.SLOWNESS, 1, 8.0f)),
            Map.entry("tangmen_trial", new DomainDef("唐门机关域", 24.0, StatusEffects.SLOWNESS, 0, 2.2f)),
            Map.entry("garden_guardian", new DomainDef("冰火毒域", 28.0, StatusEffects.POISON, 1, 3.2f)));

    private static DomainDef domainOf(String key) {
        return DOMAINS.getOrDefault(key, new DomainDef("本命领域", 24.0, StatusEffects.SLOWNESS, 0, 1.0f));
    }

    private static float skillDamageMul(String key) {
        return key == null ? 1.0f : SKILL_DMG_MUL.getOrDefault(key, 1.0f);
    }

    // v1.3.3 首领准入等级（用于动态挑战的等级档案，与 NPC 文案 / 任务门槛保持一致）
    private static final Map<String, Integer> BOSS_GATE_LV = Map.ofEntries(
            Map.entry("hu_lie_na", 20), Map.entry("xie_yue", 20), Map.entry("yan", 25),
            Map.entry("tang_san", 30), Map.entry("gu_rong", 50), Map.entry("tang_hao", 60),
            Map.entry("bo_sai_xi", 70), Map.entry("bi_dong", 75), Map.entry("tang_chen", 80),
            Map.entry("ice_scorpion", 86), Map.entry("titan_ape", 80),
            Map.entry("azure_bull_python", 82), Map.entry("deep_sea_whale", 90));

    /** 多人血量倍率：1 + 0.70 × (N − 1)，单 / 双 / 四人为 1 / 1.7 / 3.1 倍。 */
    private static double partyFactor(int n) {
        return 1.0 + 0.70 * (Math.max(1, Math.min(8, n)) - 1);
    }

    private static int medianLevel(ServerWorld w, LivingEntity boss) {
        java.util.List<Integer> lv = new java.util.ArrayList<>();
        for (ServerPlayerEntity sp : w.getPlayers()) {
            if (!sp.isAlive() || sp.isSpectator() || sp.isCreative()) continue;
            if (sp.squaredDistanceTo(boss) > 64.0 * 64.0) continue;
            lv.add(Math.max(1, Math.min(100, GrowthManager.readScore(sp.getScoreboard(), sp, "dl_power"))));
        }
        if (lv.isEmpty()) return 1;
        java.util.Collections.sort(lv);
        return lv.get(lv.size() / 2);
    }

    /**
     * v1.3.3 多人 / 动态难度：
     *  - 开场按 64 格内非旁观玩家数锁定人数 N，生命 ×[1 + 0.70×(N−1)]，开打后锁定、迟到不增血、不回血；
     *  - 任一参战者带 dl_dyn_challenge 标记时启用动态档案：取中位等级向下取整到十级（不低于准入、不高于 90），
     *    每高 10 级生命 +25%，同级高年份 / 装备优势保留；
     *  - 重载后从 dl_boss_n_N / dl_boss_dyn_XX 标签恢复，不重复缩放。
     */
    private static void tickMultiScale(ServerWorld w, LivingEntity boss, Actor a) {
        if (a.scaleCd > 0) {
            a.scaleCd--;
            return;
        }
        a.scaleCd = 40;
        int stored = 0;
        String pre = "dl_boss_n_";
        for (String t : boss.getCommandTags()) {
            if (t.startsWith(pre)) {
                try {
                    stored = Integer.parseInt(t.substring(pre.length()));
                } catch (NumberFormatException ignored) {
                }
            }
        }
        if (a.playerScale > 0) {
            return; // 开场已锁定
        }
        if (stored > 0) {
            a.playerScale = stored;
            return;
        }
        int n = 0;
        boolean dynamic = false;
        for (ServerPlayerEntity sp : w.getPlayers()) {
            if (!sp.isAlive() || sp.isSpectator() || sp.isCreative()) continue;
            if (sp.squaredDistanceTo(boss) > 64.0 * 64.0) continue;
            n++;
            if (sp.getCommandTags().contains("dl_dyn_challenge")) {
                dynamic = true;
            }
        }
        n = Math.max(1, Math.min(8, n));
        a.playerScale = n;
        EntityAttributeInstance at = boss.getAttributeInstance(EntityAttributes.GENERIC_MAX_HEALTH);
        if (at == null) {
            return;
        }
        double base = at.getBaseValue();
        double factor = partyFactor(n);
        double dynMul = 1.0;
        int gate = BOSS_GATE_LV.getOrDefault(a.key, 20);
        if (dynamic) {
            int median = medianLevel(w, boss);
            int eff = Math.max(gate, Math.min(90, (median / 10) * 10));
            dynMul = 1.0 + 0.25 * ((eff - gate) / 10.0); // 每高 10 级生命 +25%
            for (ServerPlayerEntity sp : nearPlayers(w, boss.getPos(), 48.0)) {
                sp.sendMessage(Text.literal("『" + a.def.title + "』动态挑战：等级档案 Lv." + eff
                        + " / 准入门槛 Lv." + gate + " → 生命 ×" + String.format("%.2f", dynMul)
                        + " ｜ 人数 " + n + " → ×" + String.format("%.2f", factor))
                        .formatted(Formatting.AQUA), true);
            }
        }
        at.setBaseValue(base * factor * dynMul);
        boss.setHealth((float) Math.min(boss.getMaxHealth(), at.getBaseValue()));
        boss.getCommandTags().removeIf(t -> t.startsWith(pre) || t.startsWith("dl_boss_dyn_"));
        boss.addCommandTag(pre + n);
        boss.addCommandTag("dl_boss_dyn_" + Math.round(dynMul * 100));
    }

    /** 本命领域：战斗开始后常驻展开；60% 生命强化；领域内持续施加该 Boss 主题压制并造成少量领域伤害。 */
    private static void tickDomain(ServerWorld w, LivingEntity boss, Actor a, BossDef def) {
        DomainDef dm = domainOf(def.key);
        if (!a.domainOn) {
            a.domainOn = true;
            a.domFxCd = 0;
            a.domDmgCd = 0;
            for (ServerPlayerEntity sp : nearPlayers(w, boss.getPos(), 48.0)) {
                sp.sendMessage(Text.literal("『" + def.title + "』展开本命领域 · " + dm.name)
                        .formatted(Formatting.YELLOW, Formatting.BOLD), true);
            }
            playSnd(w, boss.getPos(), "douluo:skill_cast", 1.3f, 0.6f);
        }
        if (a.domFxCd > 0) {
            a.domFxCd--;
        }
        if (a.domFxCd <= 0) {
            a.domFxCd = 55;
            float f = (float) (dm.radius * 2.0);
            fxGround(w, def.key, def.baseCmd + SH_RING, groundAt(w, boss.getPos()), f * 0.35f, f,
                    70, a.phase2 ? -16f : 8f, 64f);
        }
        if (a.domDmgCd > 0) {
            a.domDmgCd--;
        }
        boolean pulse = false;
        if (a.domDmgCd <= 0) {
            a.domDmgCd = 40;
            pulse = true;
        }
        Vec3d bp = boss.getPos();
        int amp = Math.min(3, dm.amp + (a.phase2 ? 1 : 0));
        float dmg = dm.dmg * a.damageMul();
        for (ServerPlayerEntity sp : nearPlayers(w, bp, dm.radius + 1.0)) {
            if (sp.isCreative()) {
                continue;
            }
            Vec3d p = sp.getPos();
            if (Math.hypot(p.x - bp.x, p.z - bp.z) > dm.radius || Math.abs(p.y - bp.y) > 6.0) {
                continue;
            }
            sp.addStatusEffect(new StatusEffectInstance(dm.effect, 70, amp, false, false, true));
            if (pulse) {
                sp.damage(w.getDamageSources().indirectMagic(boss, boss), dmg);
            }
        }
    }

    private static boolean isVictim(LivingEntity e) {
        if (e == null || !e.isAlive()) {
            return false;
        }
        if (e instanceof ServerPlayerEntity sp) {
            return !sp.isSpectator() && !sp.isCreative();
        }
        if (e instanceof PlayerEntity || e instanceof ArmorStandEntity) {
            return false;
        }
        return e.getCommandTags().contains("dl_target_dummy");
    }

    // ====================================================================== 数学工具

    private static float yawTo(Vec3d from, Vec3d to) {
        return (float) Math.toDegrees(Math.atan2(-(to.x - from.x), to.z - from.z));
    }

    private static float angleDiff(float a, float b) {
        float d = (a - b) % 360f;
        if (d > 180f) {
            d -= 360f;
        }
        if (d < -180f) {
            d += 360f;
        }
        return d;
    }

    private static float yawOf(Vec3d dir) {
        return (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
    }

    private static float pitchOf(Vec3d dir) {
        double len = Math.sqrt(dir.x * dir.x + dir.z * dir.z);
        return (float) -Math.toDegrees(Math.atan2(dir.y, len));
    }

    private static double distToSegment2D(Vec3d p, Vec3d a, Vec3d b) {
        double abx = b.x - a.x, abz = b.z - a.z;
        double l2 = abx * abx + abz * abz;
        if (l2 < 1e-6) {
            return Math.hypot(p.x - a.x, p.z - a.z);
        }
        double t = MathHelper.clamp(((p.x - a.x) * abx + (p.z - a.z) * abz) / l2, 0.0, 1.0);
        return Math.hypot(p.x - (a.x + abx * t), p.z - (a.z + abz * t));
    }

    private static float clamp01(float v) {
        return v < 0f ? 0f : (v > 1f ? 1f : v);
    }

    private static float easeOut(float t) {
        t = clamp01(t);
        return 1f - (1f - t) * (1f - t);
    }

    private static float easeIn(float t) {
        t = clamp01(t);
        return t * t;
    }

    private static float smooth(float t) {
        t = clamp01(t);
        return t * t * (3f - 2f * t);
    }

    private static void playSnd(ServerWorld w, Vec3d p, String id, float vol, float pitch) {
        try {
            w.playSound(null, p.x, p.y, p.z, SoundEvent.of(new Identifier(id)), SoundCategory.HOSTILE, vol, pitch);
        } catch (Exception ignored) {
        }
    }

    // ====================================================================== 动作关键帧工厂

    private static Motion mIdle() {
        return (c, t) -> new Pose();
    }

    /** 蓄力抬升→砸下→收招。 */
    private static Motion mSlam(int wind, int hit, double up, double lunge, float pUp, float pDown) {
        return (c, t) -> {
            Pose o = new Pose();
            double U = c.S(up), L = c.S(lunge), B = c.S(0.35);
            if (t < wind) {
                float k = easeOut(t / (float) Math.max(1, wind));
                o.up = U * k;
                o.fwd = -B * k;
                o.pitch = pUp * k;
            } else if (t < hit) {
                float k = easeIn((t - wind) / (float) Math.max(1, hit - wind));
                o.up = U * (1 - k);
                o.fwd = -B + (B + L) * k;
                o.pitch = pUp + (pDown - pUp) * k;
            } else {
                float k = 1f - smooth((t - hit) / (float) Math.max(1, c.total - hit - 4));
                o.fwd = L * k;
                o.pitch = pDown * k;
            }
            return o;
        };
    }

    /** 下蹲蓄力→直线冲撞→收招。 */
    private static Motion mDash(int prep, int d0, int d1, double dist, float pPrep, float pDash) {
        return (c, t) -> {
            Pose o = new Pose();
            double D = c.S(dist), B = c.S(0.3);
            if (t < prep) {
                float k = easeOut(t / (float) Math.max(1, prep));
                o.fwd = -B * k;
                o.pitch = pPrep * k;
            } else if (t < d0) {
                o.fwd = -B;
                o.pitch = pPrep;
            } else if (t < d1) {
                float k = smooth((t - d0) / (float) Math.max(1, d1 - d0));
                o.fwd = -B + (D + B) * k;
                o.pitch = pPrep + (pDash - pPrep) * k;
            } else {
                float k = 1f - smooth((t - d1) / (float) Math.max(1, c.total - d1 - 4));
                o.fwd = D * k;
                o.pitch = pDash * k;
            }
            return o;
        };
    }

    /** 原地旋转（横扫/风暴/漩涡）。 */
    private static Motion mSpin(float turns, double up, float pitch, int wind) {
        return (c, t) -> {
            Pose o = new Pose();
            float p = clamp01(t / (float) c.total);
            float env = smooth(clamp01(t / (float) Math.max(1, wind))) * (1f - smooth(clamp01((p - 0.82f) / 0.18f)));
            o.yaw = 360f * turns * smooth(p) * env;
            o.up = c.S(up) * env;
            o.pitch = pitch * env;
            return o;
        };
    }

    /** 升空悬浮（真身/蓄力大招）。 */
    private static Motion mRise(int upTick, int downTick, double height, float spinDeg, float pitch, int wind) {
        return (c, t) -> {
            Pose o = new Pose();
            float up = smooth((t - upTick) / (float) Math.max(1, wind));
            float down = 1f - smooth((t - downTick) / (float) Math.max(1, c.total - downTick - 4));
            float env = up * down;
            o.up = c.S(height) * env;
            o.yaw = spinDeg * up * down;
            o.pitch = pitch * env;
            return o;
        };
    }

    /** 前刺（三叉戟/尾刺/光束吟唱）。 */
    private static Motion mThrust(int wind, int hit, double lunge, float pitch) {
        return (c, t) -> {
            Pose o = new Pose();
            double L = c.S(lunge), B = c.S(0.25);
            if (t < wind) {
                float k = easeOut(t / (float) Math.max(1, wind));
                o.fwd = -B * k;
                o.pitch = -pitch * 0.5f * k;
            } else if (t < hit) {
                float k = easeOut((t - wind) / (float) Math.max(1, hit - wind));
                o.fwd = -B + (B + L) * k;
                o.pitch = -pitch * 0.5f + pitch * 1.5f * k;
            } else {
                float k = 1f - smooth((t - hit) / (float) Math.max(1, c.total - hit - 4));
                o.fwd = L * k;
                o.pitch = pitch * k;
            }
            return o;
        };
    }

    /** 多段连击：每次命中一个前冲/俯仰/侧摆摆动窗口。 */
    private static Motion mCombo(int[] hits, double lunge, float pitch, float[] yaws, float[] pitches) {
        return (c, t) -> {
            Pose o = new Pose();
            // 基础呼吸式蓄势
            float base = (float) Math.sin(Math.PI * clamp01(t / (float) c.total));
            o.pitch = pitch * 0.25f * base;
            for (int i = 0; i < hits.length; i++) {
                int h = hits[i];
                float k = 1f - Math.abs(t - h) / 8f;
                if (k > 0) {
                    float swing = (float) Math.sin(Math.PI * 0.5f * k);
                    o.fwd += c.S(lunge) * swing * (i % 2 == 0 ? 1 : 0.72);
                    o.yaw += (yaws == null ? 0f : yaws[i % yaws.length]) * swing;
                    o.pitch += (pitches == null ? pitch : pitches[i % pitches.length]) * swing;
                }
            }
            return o;
        };
    }

    /** 跃向施法瞬间目标位置后砸落。 */
    private static Motion mLeap(int rise0, int rise1, int land, double height) {
        return (c, t) -> {
            Pose o = new Pose();
            double H = c.S(height);
            if (t < rise0) {
                o.pitch = 8f * (t / (float) Math.max(1, rise0));
            } else if (t < rise1) {
                float k = smooth((t - rise0) / (float) Math.max(1, rise1 - rise0));
                o.up = H * k;
                o.fwd = c.tf * k;
                o.side = c.ts * k;
                o.pitch = -14f * k;
            } else if (t < land) {
                float k = easeIn((t - rise1) / (float) Math.max(1, land - rise1));
                o.up = H * (1 - k) + Math.sin(k * Math.PI) * c.S(height * 0.12);
                o.fwd = c.tf;
                o.side = c.ts;
                o.pitch = 22f * k;
            } else {
                float k = 1f - smooth((t - land) / (float) Math.max(1, c.total - land - 5));
                o.fwd = c.tf * k;
                o.side = c.ts * k;
                o.pitch = 22f * k;
            }
            return o;
        };
    }

    /** 从 A 点到 B 点的直线位移关键帧（月影步/狐影迷踪等）。 */
    private static Motion mGlide(int d0, int d1, double f0, double f1, double s0, double s1, double up0, double up1, float pitch) {
        return (c, t) -> {
            Pose o = new Pose();
            double f = c.S(f0), s = c.S(s0), u = c.S(up0);
            if (t < d0) {
                float k = smooth(t / (float) Math.max(1, d0));
                o.fwd = f * k;
                o.side = s * k;
                o.pitch = -pitch * 0.5f * k;
            } else if (t < d1) {
                float k = smooth((t - d0) / (float) Math.max(1, d1 - d0));
                o.fwd = f + (c.S(f1) - f) * k;
                o.side = s + (c.S(s1) - s) * k;
                o.up = u + (c.S(up1) - u) * Math.sin(k * Math.PI);
                o.pitch = pitch * k;
            } else {
                float k = 1f - smooth((t - d1) / (float) Math.max(1, c.total - d1 - 4));
                o.fwd = c.S(f1) * k;
                o.side = c.S(s1) * k;
                o.pitch = pitch * k;
            }
            return o;
        };
    }

    // ====================================================================== 特效实体（BossFx）

    private enum FxKind {GROUND, ARC, BEAM, PILLAR, SPIKE, WAVE, ORB, ORBIT}

    private static final class Bfx {
        final ServerWorld w;
        final String worldKey, key;
        final DisplayEntity.ItemDisplayEntity e;
        final FxKind kind;
        final int life;
        int age = 0;
        Vec3d pos;
        Vec3d vel = Vec3d.ZERO;
        double gravity = 0;
        final float sx0, sy0, sz0, sx1, sy1, sz1;
        float yaw, yawSpin, pitch;
        final boolean billboard;
        final float view;
        // ORBIT
        Vec3d center;
        double angle, radius, height, speed;
        // 底部锚定（PILLAR / SPIKE 缩放时保持底边贴地）
        float anchorY = Float.NaN;

        Bfx(ServerWorld w, String key, DisplayEntity.ItemDisplayEntity e, FxKind kind, Vec3d pos, int life,
            float sx0, float sy0, float sz0, float sx1, float sy1, float sz1,
            float yaw, float yawSpin, float pitch, boolean billboard, float view) {
            this.w = w;
            this.worldKey = w.getRegistryKey().getValue().toString();
            this.key = key;
            this.e = e;
            this.kind = kind;
            this.pos = pos;
            this.life = Math.max(2, life);
            this.sx0 = sx0;
            this.sy0 = sy0;
            this.sz0 = sz0;
            this.sx1 = sx1;
            this.sy1 = sy1;
            this.sz1 = sz1;
            this.yaw = yaw;
            this.yawSpin = yawSpin;
            this.pitch = pitch;
            this.billboard = billboard;
            this.view = view;
        }

        void update() {
            float t = Math.min(1f, age / (float) life);
            float curve;
            if (kind == FxKind.ORBIT) {
                curve = t < 0.82f ? 1f : Math.max(0f, 1f - (t - 0.82f) / 0.18f);
            } else {
                float grow = 1f - (1f - t) * (1f - t) * (1f - t);
                float fade = 1f - t * t * t * t;
                curve = grow * fade;
            }
            float sx = sx0 + (sx1 - sx0) * curve;
            float sy = sy0 + (sy1 - sy0) * curve;
            float sz = sz0 + (sz1 - sz0) * curve;
            switch (kind) {
                case WAVE, ORB -> {
                    if (gravity != 0) {
                        vel = vel.add(0, -gravity, 0);
                    }
                    pos = pos.add(vel);
                    yaw += yawSpin;
                }
                case ORBIT -> {
                    angle += speed;
                    pos = center.add(Math.cos(angle) * radius, height + Math.sin(age * 0.12) * 0.18, Math.sin(angle) * radius);
                    yaw += yawSpin;
                }
                default -> {
                    if (!billboard) {
                        yaw += yawSpin;
                    }
                }
            }
            float usePitch = kind == FxKind.GROUND ? 0f : pitch;
            float useYaw = billboard ? 0f : yaw;
            Vec3d drawPos = pos;
            if (!Float.isNaN(anchorY)) {
                drawPos = new Vec3d(pos.x, anchorY + 0.5 * sy, pos.z);
            }
            SkillFxManager.applyBossDisplay(e, drawPos.x, drawPos.y, drawPos.z, Math.max(0.001f, sx), Math.max(0.001f, sy),
                    Math.max(0.001f, sz), useYaw, usePitch, billboard, view);
        }
    }

    private static Bfx spawnFx(ServerWorld w, String key, int cmd, FxKind kind, Vec3d pos,
                               float sx0, float sy0, float sz0, float sx1, float sy1, float sz1,
                               int life, float yaw, float yawSpin, float pitch, boolean bill, float view) {
        DisplayEntity.ItemDisplayEntity e = SkillFxManager.spawnBossDisplay(w, cmd, pos, sx0, sy0, sz0,
                bill ? 0f : yaw, pitch, bill, view, FX_TAG, FX_TAG + "_" + key);
        Bfx f = new Bfx(w, key, e, kind, pos, life, sx0, sy0, sz0, sx1, sy1, sz1, yaw, yawSpin, pitch, bill, view);
        FX.add(f);
        return f;
    }

    private static Bfx fxGround(ServerWorld w, String key, int cmd, Vec3d pos, float s0, float s1, int life, float spin, float view) {
        return spawnFx(w, key, cmd, FxKind.GROUND, pos, s0, s0, s0, s1, s1, s1, life, 0f, spin, 0f, false, view);
    }

    private static Bfx fxArc(ServerWorld w, String key, int cmd, Vec3d pos, float s0, float s1, int life, float spin, float view) {
        return spawnFx(w, key, cmd, FxKind.ARC, pos, s0, s0, 1f, s1, s1, 1f, life, 0f, spin, 0f, true, view);
    }

    private static void fxBeam(ServerWorld w, String key, int cmd, Vec3d a, Vec3d b, float thick, int life) {
        Vec3d dir = b.subtract(a);
        double len = dir.length();
        if (len < 0.05) {
            return;
        }
        Vec3d mid = a.add(dir.multiply(0.5));
        spawnFx(w, key, cmd, FxKind.BEAM, mid, thick * 1.5f, thick * 1.5f, (float) len,
                thick * 0.55f, thick * 0.55f, (float) len, life, yawOf(dir), 0f, pitchOf(dir), false, 64f);
    }

    private static void fxPillar(ServerWorld w, String key, int cmd, Vec3d ground, float width, float height, int life) {
        Vec3d pos = ground.add(0, height * 0.5, 0);
        Bfx f = spawnFx(w, key, cmd, FxKind.PILLAR, pos, width, height * 0.12f, 1f, width, height, 1f, life, 0f, 0f, 0f, true, 64f);
        f.anchorY = (float) ground.y;
    }

    private static void fxSpike(ServerWorld w, String key, int cmd, Vec3d ground, float yw, float width, float height, int life) {
        Vec3d pos = ground.add(0, height * 0.5, 0);
        Bfx f = spawnFx(w, key, cmd, FxKind.SPIKE, pos, width, height * 0.1f, width, width, height, width, life, yw, 0f, 0f, false, 48f);
        f.anchorY = (float) ground.y;
    }

    private static void fxWave(ServerWorld w, String key, int cmd, Vec3d from, float yw, float width, float height, int life, Vec3d vel) {
        Vec3d pos = from.add(0, height * 0.5, 0);
        Bfx f = spawnFx(w, key, cmd, FxKind.WAVE, pos, width, height * 0.25f, 1f, width, height, 1f, life, yw, 0f, 0f, false, 64f);
        f.vel = vel;
    }

    private static void fxOrb(ServerWorld w, String key, int cmd, Vec3d pos, Vec3d vel, float s0, float s1, int life, double grav) {
        Bfx f = spawnFx(w, key, cmd, FxKind.ORB, pos, s0, s0, s0, s1, s1, s1, life, 0f, 18f, 0f, false, 48f);
        f.vel = vel;
        f.gravity = grav;
    }

    private static void fxOrbit(ServerWorld w, String key, int cmd, Vec3d center, double radius, double height,
                                float scale, int life, double angle0, double speed) {
        Vec3d p0 = center.add(Math.cos(angle0) * radius, height, Math.sin(angle0) * radius);
        Bfx f = spawnFx(w, key, cmd, FxKind.ORBIT, p0, scale, scale, scale, scale, scale, scale, life, 0f, 14f, 0f, false, 48f);
        f.center = center;
        f.angle = angle0;
        f.radius = radius;
        f.height = height;
        f.speed = speed;
    }

    // ====================================================================== 13 位 Boss 技能表

    static {
        buildTitanApe();
        buildAzureBullPython();
        buildIceScorpion();
        buildDeepSeaWhale();
        buildHuLieNa();
        buildXieYue();
        buildYan();
        buildGuRong();
        buildTangHao();
        buildBoSaiXi();
        buildTangChen();
        buildTangSan();
        buildBiDong();
    }

    private static BossDef def(String key, String title, double dy, float scale, double size, Formatting fmt,
                               int r, int g, int b, int baseCmd, float castPitch) {
        BossDef d = new BossDef(key, title, dy, scale, size, fmt, r, g, b, baseCmd, castPitch);
        DEFS.put(key, d);
        return d;
    }

    // ---- 1 泰坦巨猿（土金 · 巨兽）: 崩山重拳 / 震地践踏 / 战争咆哮 / 泰山压顶[狂暴]
    private static void buildTitanApe() {
        BossDef d = def("titan_ape", "泰坦巨猿", 8.53, 17.5f, 5.0, Formatting.GOLD, 196, 128, 54, 5600, 0.55f);
        d.add(new SkillDef("崩山重拳", 9, 46, 0, 22, false)
                .motion(mSlam(18, 24, 0.95, 1.15, -14f, 18f))
                .effect((c, t) -> {
                    Vec3d imp = c.point(c.S(1.15), 0, 0);
                    Vec3d ig = groundAt(c.w, imp);
                    if (t == 0) {
                        c.telegraph(ig, 5.2, 26);
                        c.snd("douluo:boss_roar_ape", 1.5f, 0.9f);
                    }
                    if (t == 12) {
                        c.pt(ParticleTypes.LARGE_SMOKE, c.eye().add(c.fwd.multiply(c.S(0.4))), 14, 1.2 * c.def.size * 0.2);
                    }
                    if (t == 24) {
                        c.ground(SH_CIRCLE, ig, 2.0f, 10.4f, 30, 6f);
                        c.ground(SH_RING, ig, 2.2f, 11.6f, 26, 18f);
                        c.ground(SH_RING, ig, 1.2f, 8.0f, 22, -26f);
                        c.specialGround(ig, 2.4f, 9.8f, 30, 0f);
                        c.arc(SH_SLASH, ig.add(0, 2.9, 0), 2.6f, 6.0f, 16, 26f);
                        for (int i = 0; i < 7; i++) {
                            double a = i * Math.PI * 2 / 7 + 0.3;
                            Vec3d sp = ig.add(Math.cos(a) * 3.4, 0, Math.sin(a) * 3.4);
                            c.spikeFx(sp, (float) Math.toDegrees(a), 2.0f, 4.2f + (i % 3) * 0.9f, 22);
                        }
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, ig.add(0, 0.6, 0), 2, 1.5);
                        c.pt(ParticleTypes.CRIT, ig.add(0, 0.8, 0), 40, 4.5);
                        c.dust(ig.add(0, 1.2, 0), 60, 5.0, 2.6f);
                        c.snd("entity.generic.explode", 2.0f, 0.55f);
                        c.snd("douluo:boss_roar_ape", 1.8f, 0.7f);
                        c.hitCircle(ig, 9.0, 11f, false, 1.35, 0.75, st(StatusEffects.SLOWNESS, 3.0));
                    }
                }));
        d.add(new SkillDef("震地践踏", 7, 38, 0, 14, false)
                .motion(mSlam(14, 19, 0.45, 0.0, -10f, 14f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.telegraph(g, 6.2, 20);
                    }
                    if (t == 19) {
                        c.ground(SH_CIRCLE, g, 2.4f, 12.4f, 28, 8f);
                        for (int i = 0; i < 3; i++) {
                            c.ground(SH_RING, g, 2.0f + i * 1.4f, 8.0f + i * 2.8f, 24 + i * 4, i % 2 == 0 ? 16f : -16f);
                        }
                        for (int i = 0; i < 8; i++) {
                            double a = i * Math.PI / 4;
                            c.spikeFx(g.add(Math.cos(a) * 4.6, 0, Math.sin(a) * 4.6), (float) Math.toDegrees(a), 1.6f, 3.0f + (i % 2) * 1.1f, 18);
                        }
                        c.pt(ParticleTypes.LARGE_SMOKE, g.add(0, 0.8, 0), 30, 4.2);
                        c.dust(g.add(0, 0.9, 0), 50, 4.0, 2.2f);
                        c.snd("entity.iron_golem.step", 1.8f, 0.5f);
                        c.snd("entity.generic.explode", 1.4f, 0.7f);
                        c.hitCircle(g, 7.2, 8f, false, 0.95, 0.45, st(StatusEffects.SLOWNESS, 4.0, 0));
                    }
                }));
        d.add(new SkillDef("战争咆哮", 14, 44, 0, 16, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float up = smooth(clamp01(t / 10f)) * (1f - smooth(clamp01((t - 26) / 16f)));
                    o.pitch = -18f * up;
                    o.up = c.S(0.15) * up;
                    o.fwd = -c.S(0.12) * up;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.ringBurst(g, 0.8, 4.5, 22, 10f);
                        c.snd("douluo:boss_roar_ape", 1.9f, 0.8f);
                    }
                    if (t == 12) {
                        c.ground(SH_RING, g, 2.0f, 12.0f, 24, 22f);
                        c.ground(SH_CIRCLE, g, 3.0f, 9.0f, 24, -6f);
                        for (int i = -2; i <= 2; i++) {
                            Vec3d dirp = c.point(c.S(2.4 + Math.abs(i) * 0.2), i * 2.2, 2.4);
                            c.arc(SH_SLASH, dirp, 2.6f, 5.6f, 20, i * 14f);
                        }
                        c.pt(ParticleTypes.SONIC_BOOM, c.eye().add(c.fwd.multiply(c.S(0.8))), 1, 0.1);
                        c.pt(ParticleTypes.CLOUD, c.eye().add(c.fwd.multiply(c.S(1.2))), 26, 2.4);
                        c.snd("entity.warden.sonic_boom", 2.0f, 0.6f);
                        c.hitSector(c.yaw, 68, 13.5, 6f, true, 1.8, 0.65, st(StatusEffects.WEAKNESS, 6.0), st(StatusEffects.SLOWNESS, 3.0));
                    }
                }));
        d.add(new SkillDef("泰山压顶", 12, 62, 4, 26, true)
                .motion(mLeap(6, 24, 44, 3.2))
                .effect((c, t) -> {
                    Vec3d land = groundAt(c.w, c.point(c.tf, c.ts, 0));
                    if (t == 0) {
                        c.snd("douluo:boss_roar_ape", 1.7f, 0.72f);
                        c.ringBurst(c.gOrigin(), 1.0, 5.0, 18, 12f);
                    }
                    if (t == 26) {
                        c.telegraph(land, 6.0, 20);
                        c.snd("entity.phantom.flap", 1.5f, 0.6f);
                    }
                    if (t == 44) {
                        c.ground(SH_CIRCLE, land, 2.0f, 12.2f, 32, 8f);
                        c.ground(SH_RING, land, 1.6f, 13.8f, 28, -20f);
                        c.ground(SH_RING, land, 1.0f, 9.4f, 24, 24f);
                        c.specialGround(land, 2.2f, 11.2f, 30, 0f);
                        for (int i = 0; i < 9; i++) {
                            double a = i * Math.PI * 2 / 9;
                            c.spikeFx(land.add(Math.cos(a) * 4.4, 0, Math.sin(a) * 4.4), (float) Math.toDegrees(a), 2.2f, 5.0f + (i % 3), 24);
                            c.spikeFx(land.add(Math.cos(a + 0.35) * 2.4, 0, Math.sin(a + 0.35) * 2.4), (float) Math.toDegrees(a), 1.5f, 3.0f, 20);
                        }
                        c.arc(SH_SPECIAL, land.add(0, 3.0, 0), 3.0f, 7.2f, 18, 0f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, land.add(0, 0.8, 0), 3, 2.2);
                        c.pt(ParticleTypes.LARGE_SMOKE, land.add(0, 1.0, 0), 36, 5.0);
                        c.dust(land.add(0, 1.4, 0), 80, 5.5, 2.8f);
                        c.snd("entity.generic.explode", 2.2f, 0.5f);
                        c.snd("douluo:boss_roar_ape", 1.9f, 0.65f);
                        c.hitCircle(land, 8.6, 15f, false, 1.5, 0.8, st(StatusEffects.SLOWNESS, 4.0, 1));
                    }
                }));
    }

    // ---- 2 天青牛蟒（青蓝 · 巨兽）: 牛角冲撞 / 蟒尾横扫 / 天青雷息 / 碧磷毒雾
    private static void buildAzureBullPython() {
        BossDef d = def("azure_bull_python", "天青牛蟒", 8.53, 17.5f, 3.4, Formatting.AQUA, 64, 196, 214, 5610, 0.6f);
        d.add(new SkillDef("牛角冲撞", 8, 42, 0, 24, false)
                .motion(mDash(10, 14, 30, 1.75, 9f, 16f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_dragon", 1.6f, 0.9f);
                        c.dust(g.add(0, 0.3, 0), 26, 2.2, 1.8f);
                    }
                    if (t >= 14 && t < 30) {
                        Vec3d p = c.point(c.S(1.75 * smooth((t - 14) / 16f)), 0, 0.2);
                        if (t % 2 == 0) {
                            c.arc(SH_SLASH, p.add(0, 3.0, 0), 2.2f, 4.0f, 10, 20f);
                            c.orbFx(p.add(0, 2.6, 0), Vec3d.ZERO, 0.8f, 0.3f, 9, 0);
                        }
                        c.pt(ParticleTypes.ELECTRIC_SPARK, p.add(0, 2.2, 0), 6, 1.4);
                    }
                    if (t == 22) {
                        c.snd("entity.ravager.attack", 1.6f, 0.6f);
                        Vec3d end = c.point(c.S(1.75), 0, 0.4);
                        c.beamFx(g.add(0, 2.4, 0), end.add(0, 2.4, 0), 1.4f, 12);
                        c.hitLine(g, end, 5.2, 12f, false, 1.4, 0.6);
                    }
                    if (t == 30) {
                        Vec3d end = c.point(c.S(1.75), 0, 0);
                        c.ground(SH_RING, end, 2.0f, 8.0f, 20, 16f);
                        c.pt(ParticleTypes.CRIT, end.add(0, 1.2, 0), 26, 3.4);
                        c.snd("entity.generic.explode", 1.3f, 0.8f);
                    }
                }));
        d.add(new SkillDef("蟒尾横扫", 7, 36, 0, 12, false)
                .motion(mSpin(1f, 0.3, 9f, 8))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_dragon", 1.3f, 1.2f);
                    }
                    if (t == 15) {
                        c.ground(SH_RING, g, 2.4f, 10.4f, 24, 26f);
                        c.ground(SH_CIRCLE, g, 2.0f, 8.4f, 22, -8f);
                        for (int i = 0; i < 6; i++) {
                            double a = i * Math.PI / 3;
                            c.arc(SH_SLASH, g.add(Math.cos(a) * 3.6, 3.2, Math.sin(a) * 3.6), 2.8f, 5.6f, 16, 40f);
                        }
                        c.pt(ParticleTypes.SPLASH, g.add(0, 2.6, 0), 40, 4.0);
                        c.pt(ParticleTypes.ELECTRIC_SPARK, g.add(0, 2.4, 0), 24, 4.4);
                        c.snd("entity.player.attack.sweep", 1.8f, 0.5f);
                        c.snd("entity.generic.explode", 1.2f, 0.9f);
                        c.hitCircle(g, 9.0, 10f, false, 1.35, 0.5, st(StatusEffects.SLOWNESS, 2.5));
                    }
                }));
        d.add(new SkillDef("天青雷息", 13, 56, 0, 26, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float up = smooth(clamp01((t - 4) / 10f)) * (1f - smooth(clamp01((t - 44) / 10f)));
                    o.up = c.S(0.35) * up;
                    o.pitch = -8f * up + 10f * up * smooth(clamp01((t - 10) / 8f));
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    Vec3d mouth = c.point(c.S(0.45), 0, 0.72 * c.S(1.0) + 0.35);
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    Vec3d end = new Vec3d(tg.x, mouth.y, tg.z);
                    if (t == 0) {
                        c.snd("douluo:boss_roar_dragon", 1.7f, 0.8f);
                        c.telegraph(tg, 2.6, 46);
                    }
                    int[] pulses = {16, 26, 36};
                    for (int i = 0; i < pulses.length; i++) {
                        if (t == pulses[i]) {
                            c.beamFx(mouth, end, 1.5f, 12);
                            c.beamFx(mouth.add(c.right.multiply(c.S(0.3))), end.add(c.right.multiply(1.2)), 0.6f, 9);
                            c.beamFx(mouth.subtract(c.right.multiply(c.S(0.3))), end.subtract(c.right.multiply(1.2)), 0.6f, 9);
                            c.pt(ParticleTypes.ELECTRIC_SPARK, end, 34, 2.6);
                            c.pt(ParticleTypes.CRIT, mouth.add(end).multiply(0.5), 20, 1.6);
                            c.arc(SH_SLASH, end.add(0, 0.8, 0), 1.6f, 3.0f, 12, 24f);
                            c.snd("entity.lightning_bolt.impact", 1.7f, 1.1f + i * 0.1f);
                            c.hitLine(mouth, end, 3.4, 4.5f, true, 0.35, 0.1, st(StatusEffects.POISON, 4.0), st(StatusEffects.SLOWNESS, 2.0, 0));
                        }
                    }
                    if (t >= 12 && t < 40 && t % 3 == 0) {
                        c.dust(mouth, 8, 0.5, 1.4f);
                        c.pt(ParticleTypes.ELECTRIC_SPARK, mouth, 5, 0.7);
                    }
                }));
        d.add(new SkillDef("碧磷毒雾", 16, 54, 0, 28, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 12f)) * (1f - smooth(clamp01((t - 42) / 10f)));
                    o.pitch = 12f * env;
                    o.up = c.S(0.2) * env;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_poison", 1.5f, 0.7f);
                        Vec3d tg = groundAt(c.w, c.target.getPos());
                        c.telegraph(tg, 3.0, 14);
                        c.ringBurst(g, 1.0, 4.0, 16, 10f);
                    }
                    int[] spawns = {14, 22, 30};
                    for (int i = 0; i < spawns.length; i++) {
                        if (t == spawns[i]) {
                            double ox = (i - 1) * 3.4;
                            Vec3d p = groundAt(c.w, c.target.getPos().add(c.right.multiply(ox).add(c.fwd.multiply((i == 1 ? -1.2 : 1.0)))));
                            c.ground(SH_CIRCLE, p, 1.2f, 3.2f, 34, 6f);
                            c.pt(ParticleTypes.ITEM_SLIME, p.add(0, 0.5, 0), 22, 1.6);
                            final Vec3d fp = p;
                            c.at(8, () -> {
                                c.pt(ParticleTypes.SPORE_BLOSSOM_AIR, fp.add(0, 0.8, 0), 12, 1.6);
                            });
                            c.at(12, () -> {
                                c.hitCircle(fp, 3.1, 4f, true, 0, 0.05, st(StatusEffects.POISON, 6.0, 1), st(StatusEffects.SLOWNESS, 3.0, 0));
                                c.ground(SH_RING, fp, 1.0f, 3.8f, 18, 14f);
                                c.sndAt(fp, "douluo:skill_poison", 1.1f, 0.9f);
                            });
                        }
                    }
                }));
    }

    // ---- 3 冰碧帝皇蝎（冰青）: 寒冰尾刺 / 冰皇震爆 / 极冰风暴 / 冰晶护体
    private static void buildIceScorpion() {
        BossDef d = def("ice_scorpion", "冰碧帝皇蝎", 1.7, 3.4f, 1.8, Formatting.AQUA, 150, 226, 246, 5620, 0.85f);
        d.add(new SkillDef("寒冰尾刺", 6, 32, 0, 15, false)
                .motion(mThrust(10, 16, 0.85, 16f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.snd("douluo:boss_roar_scorpion", 1.4f, 1.2f);
                        c.telegraph(tg, 1.6, 14);
                    }
                    if (t == 16) {
                        Vec3d a = c.point(c.S(0.5), 0, 0.35);
                        c.hitLine(g, tg, 2.6, 10f, true, 0.6, 0.25, st(StatusEffects.SLOWNESS, 3.5, 1));
                        for (int i = 0; i < 6; i++) {
                            Vec3d p = tg.add(c.fwd.multiply(-i * 1.2));
                            c.spikeFx(p, c.yaw, 0.7f, 1.5f + (i % 2) * 0.6f, 16);
                        }
                        c.beamFx(a.add(0, 1.2, 0), tg.add(0, 0.6, 0), 0.5f, 10);
                        c.arc(SH_SLASH, tg.add(0, 0.9, 0), 1.4f, 2.4f, 12, 30f);
                        c.pt(ParticleTypes.SNOWFLAKE, tg.add(0, 0.6, 0), 30, 1.6);
                        c.snd("block.glass.break", 1.5f, 1.3f);
                        c.snd("entity.player.attack.sweep", 1.4f, 1.5f);
                    }
                }));
        d.add(new SkillDef("冰皇震爆", 9, 42, 0, 12, false)
                .motion(mSlam(16, 22, 0.7, 0.0, -12f, 14f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.telegraph(g, 4.6, 22);
                        c.snd("douluo:boss_roar_scorpion", 1.5f, 1.0f);
                    }
                    if (t == 22) {
                        c.ground(SH_CIRCLE, g, 1.6f, 9.6f, 28, 8f);
                        for (int i = 0; i < 3; i++) {
                            c.ground(SH_RING, g, 1.4f + i * 1.0f, 5.8f + i * 2.6f, 22 + i * 4, i % 2 == 0 ? 20f : -20f);
                        }
                        for (int i = 0; i < 8; i++) {
                            double a = i * Math.PI / 4 + 0.2;
                            c.spikeFx(g.add(Math.cos(a) * 3.0, 0, Math.sin(a) * 3.0), (float) Math.toDegrees(a), 0.9f, 2.2f + (i % 3) * 0.5f, 22);
                        }
                        c.pt(ParticleTypes.SNOWFLAKE, g.add(0, 0.8, 0), 50, 3.4);
                        c.pt(ParticleTypes.ITEM_SNOWBALL, g.add(0, 0.6, 0), 24, 2.8);
                        c.snd("block.glass.break", 1.8f, 0.9f);
                        c.snd("entity.generic.explode", 1.2f, 1.2f);
                        c.hitCircle(g, 5.8, 8.5f, true, 1.0, 0.4, st(StatusEffects.SLOWNESS, 4.0, 1));
                    }
                }));
        d.add(new SkillDef("极冰风暴", 15, 84, 0, 26, false)
                .motion(mSpin(1.0f, 0.35, 4f, 10))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_scorpion", 1.6f, 0.9f);
                        c.circle(g, 3.6, 70);
                        c.orbitFx(SH_ORB, g.add(0, 1.4, 0), 2.6, 0.2, 0.38f, 70, 0.0, 0.16, 5);
                    }
                    if (t >= 12 && t < 72 && (t - 12) % 11 == 0) {
                        Vec3d p = groundAt(c.w, c.target.getPos());
                        c.telegraph(p, 1.8, 12);
                        c.pt(ParticleTypes.SNOWFLAKE, p.add(0, 2.6, 0), 12, 1.0);
                        c.at(10, () -> {
                            c.hitCircle(p, 2.1, 4.5f, true, 0, 0.1, st(StatusEffects.SLOWNESS, 3.0, 1));
                            c.spikeFx(p, 0, 0.8f, 2.0f, 16);
                            c.ground(SH_RING, p, 0.6f, 2.6f, 14, 18f);
                            c.pt(ParticleTypes.SNOWFLAKE, p.add(0, 0.6, 0), 18, 1.2);
                            c.sndAt(p, "block.glass.break", 1.0f, 1.4f);
                        });
                    }
                    if (t >= 12 && t < 72 && t % 4 == 0) {
                        double a = t * 0.45;
                        c.pt(ParticleTypes.SNOWFLAKE, g.add(Math.cos(a) * 3.2, 1.6, Math.sin(a) * 3.2), 4, 0.5);
                        c.dust(g.add(Math.cos(a) * 2.2, 2.0, Math.sin(a) * 2.2), 2, 0.3, 0.9f);
                    }
                }));
        d.add(new SkillDef("冰晶护体", 18, 34, 0, 16, false)
                .motion(mRise(6, 24, 0.25, 0f, -8f, 8))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_holy", 1.2f, 1.2f);
                    }
                    if (t == 8) {
                        c.selfBuff(10.0, 1, StatusEffects.ABSORPTION, StatusEffects.RESISTANCE);
                        c.ground(SH_CIRCLE, g, 1.4f, 4.4f, 46, 10f);
                        c.ringBurst(g, 1.0f, 4.2f, 26, 16f);
                        c.orbitFx(SH_SPIKE, g.add(0, 1.2, 0), 2.0, 0.1, 0.6f, 50, 0.0, 0.12, 4);
                        c.orbitFx(SH_ORB, g.add(0, 1.6, 0), 2.4, 0.3, 0.3f, 50, 1.0, -0.1, 4);
                        c.pt(ParticleTypes.SNOWFLAKE, g.add(0, 1.4, 0), 36, 2.2);
                        c.snd("block.beacon.activate", 1.1f, 1.5f);
                    }
                }));
    }

    // ---- 4 深海魔鲸王（深蓝）: 深海漩涡 / 魔鲸摆尾 / 海啸冲击 / 深海吞噬[狂暴]
    private static void buildDeepSeaWhale() {
        BossDef d = def("deep_sea_whale", "深海魔鲸王", 1.9, 3.8f, 2.4, Formatting.BLUE, 42, 96, 212, 5630, 0.5f);
        d.add(new SkillDef("深海漩涡", 14, 74, 0, 26, false)
                .motion(mSpin(2.0f, 0.4, 6f, 10))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    Vec3d cg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.telegraph(cg, 6.0, 16);
                        c.snd("douluo:boss_roar_whale", 1.8f, 0.8f);
                    }
                    if (t == 16) {
                        c.ground(SH_CIRCLE, cg, 2.0f, 12.4f, 54, 8f);
                        c.ground(SH_SPECIAL, cg, 2.4f, 12.6f, 54, -22f);
                        c.orbitFx(SH_ORB, cg.add(0, 0.6, 0), 5.4, 0.2, 0.42f, 54, 0.0, 0.14, 6);
                    }
                    if (t >= 16 && t < 66) {
                        for (int i = 0; i < 3; i++) {
                            if ((t - 16) % 16 == i * 5) {
                                c.hitCircle(cg, 6.2, 3.2f, true, 0, 0.0, st(StatusEffects.SLOWNESS, 2.5, 0));
                                c.ground(SH_RING, cg, 4.6f, 1.0f, 16, 20f);
                                c.sndAt(cg, "entity.generic.splash", 1.6f, 0.7f);
                            }
                        }
                        // 向心吸附
                        for (ServerPlayerEntity sp : nearPlayers(c.w, cg, 11.5)) {
                            Vec3d dlt = cg.subtract(sp.getPos());
                            double len = Math.hypot(dlt.x, dlt.z);
                            if (len > 1.2 && len < 12.0) {
                                sp.addVelocity(dlt.x / len * 0.085, 0.0, dlt.z / len * 0.085);
                                sp.velocityModified = true;
                            }
                        }
                        if (t % 3 == 0) {
                            double a = t * 0.35;
                            c.pt(ParticleTypes.BUBBLE, cg.add(Math.cos(a) * 4.2, 1.0 + Math.sin(a * 1.3) * 0.8, Math.sin(a) * 4.2), 4, 0.6);
                            c.pt(ParticleTypes.SPLASH, cg.add(Math.cos(-a) * 3.0, 0.4, Math.sin(-a) * 3.0), 3, 0.6);
                        }
                    }
                    if (t == 66) {
                        c.ground(SH_RING, cg, 1.0f, 9.0f, 20, 30f);
                        c.pt(ParticleTypes.SPLASH, cg.add(0, 1.0, 0), 40, 3.6);
                        c.snd("entity.generic.splash", 1.8f, 1.2f);
                        c.snd("entity.generic.explode", 1.2f, 1.0f);
                    }
                }));
        d.add(new SkillDef("魔鲸摆尾", 8, 40, 0, 12, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 8f)) * (1f - smooth(clamp01((t - 26) / 12f)));
                    float sw = MathHelper.sin(clamp01((t - 8) / 18f) * (float) Math.PI * 2f) * 105f;
                    o.yaw = sw * env;
                    o.pitch = 8f * env * MathHelper.sin(clamp01((t - 8) / 18f) * (float) Math.PI);
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_whale", 1.5f, 1.1f);
                    }
                    if (t == 18) {
                        for (int side = -1; side <= 1; side += 2) {
                            Vec3d sp = c.point(c.S(0.9), side * c.S(0.6), 2.4);
                            c.arc(SH_SLASH, sp, 2.6f, 5.6f, 18, side * 46f);
                        }
                        c.ground(SH_RING, g, 2.2f, 10.8f, 24, -24f);
                        c.waveFx(g.add(c.fwd.multiply(c.S(0.4))), c.yaw, 6.4f, 3.0f, 18, c.fwd.multiply(0.12));
                        c.pt(ParticleTypes.SPLASH, g.add(0, 2.0, 0), 46, 4.2);
                        c.pt(ParticleTypes.CLOUD, g.add(0, 2.4, 0), 18, 3.6);
                        c.snd("entity.player.attack.sweep", 1.8f, 0.6f);
                        c.snd("entity.generic.splash", 1.6f, 0.8f);
                        c.hitSector(c.yaw, 110, 9.2, 11f, false, 1.6, 0.55, st(StatusEffects.SLOWNESS, 2.5, 0));
                    }
                }));
        d.add(new SkillDef("海啸冲击", 12, 54, 0, 28, false)
                .motion(mSlam(14, 22, 0.5, 0.3, -10f, 16f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_whale", 1.8f, 0.7f);
                        c.telegraph(g.add(c.fwd.multiply(4.0)), 4.0, 22);
                    }
                    if (t == 20) {
                        Vec3d start = g.add(c.fwd.multiply(c.S(0.5))).add(0, 0, 0);
                        int life = 26;
                        c.waveFx(start, c.yaw, 6.5f, 4.6f, life, c.fwd.multiply(0.62));
                        c.ground(SH_RING, g, 1.6f, 6.0f, 18, 16f);
                        double[] ds = {3.5, 7.5, 11.5, 15.0};
                        for (double dd : ds) {
                            int due = 20 + (int) Math.round(dd / 0.62);
                            Vec3d pp = start.add(c.fwd.multiply(dd));
                            c.at(due - 20, () -> {
                                c.hitCircle(pp, 3.1, 9f, true, 0, 0.0, st(StatusEffects.SLOWNESS, 3.5, 1));
                                c.waveFx(pp, c.yaw, 5.8f, 3.4f, 14, c.fwd.multiply(0.5));
                                c.pt(ParticleTypes.SPLASH, pp.add(0, 1.2, 0), 28, 2.6);
                                c.pt(ParticleTypes.BUBBLE, pp.add(0, 1.0, 0), 14, 2.0);
                                c.sndAt(pp, "entity.generic.splash", 1.4f, 0.8f);
                            });
                        }
                    }
                }));
        d.add(new SkillDef("深海吞噬", 16, 62, 0, 28, true)
                .motion(mRise(6, 46, 0.9, 0f, -8f, 10))
                .effect((c, t) -> {
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.telegraph(tg, 4.8, 36);
                        c.snd("douluo:boss_roar_whale", 1.9f, 0.55f);
                        c.snd("entity.elder_guardian.curse", 1.5f, 0.6f);
                    }
                    if (t == 14) {
                        c.orbitFx(SH_ORB, tg.add(0, 1.4, 0), 4.8, 0.2, 0.5f, 24, 0.0, 0.2, 6);
                    }
                    if (t == 36) {
                        c.ground(SH_CIRCLE, tg, 2.0f, 10.0f, 30, -14f);
                        c.ground(SH_SPECIAL, tg, 1.4f, 10.4f, 34, 26f);
                        c.ground(SH_RING, tg, 4.8f, 1.0f, 20, 24f);
                        c.ground(SH_RING, tg, 1.0f, 8.6f, 22, -18f);
                        c.arc(SH_SLASH, tg.add(0, 1.3, 0), 1.8f, 4.4f, 18, 44f);
                        c.pt(ParticleTypes.SQUID_INK, tg.add(0, 1.2, 0), 44, 3.2);
                        c.pt(ParticleTypes.SCULK_SOUL, tg.add(0, 1.4, 0), 22, 2.6);
                        c.pt(ParticleTypes.SONIC_BOOM, tg.add(0, 1.6, 0), 1, 0.1);
                        c.snd("entity.warden.sonic_boom", 1.9f, 0.5f);
                        c.snd("entity.generic.explode", 1.5f, 0.6f);
                        c.hitCircle(tg, 5.0, 13f, true, 0, 0.15, st(StatusEffects.BLINDNESS, 5.0), st(StatusEffects.SLOWNESS, 4.0, 1));
                    }
                }));
    }

    // ---- 5 胡列娜（粉紫 · 妖狐）: 魅惑之瞳 / 妖狐火 / 狐影迷踪 / 九尾天狐[狂暴]
    private static void buildHuLieNa() {
        BossDef d = def("hu_lie_na", "胡列娜", 0.47, 0.93f, 1.0, Formatting.LIGHT_PURPLE, 255, 112, 170, 5640, 1.15f);
        d.add(new SkillDef("魅惑之瞳", 16, 42, 0, 20, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 12f)) * (1f - smooth(clamp01((t - 28) / 12f)));
                    o.pitch = -8f * env;
                    o.yaw = 10f * env * MathHelper.sin(t * 0.28f);
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d eye = c.eye();
                    if (t == 0) {
                        c.snd("douluo:skill_shadow", 1.3f, 1.3f);
                    }
                    if (t == 14) {
                        Vec3d tp = c.target.getPos().add(0, c.target.getHeight() * 0.62, 0);
                        c.beamFx(eye, tp, 0.42f, 12);
                        c.arc(SH_SPECIAL, eye, 0.9f, 1.6f, 14, 0f);
                        c.specialArc(eye, 0.8f, 1.9f, 18, 0f);
                        c.pt(ParticleTypes.HEART, c.target.getPos().add(0, c.target.getHeight() + 0.5, 0), 16, 0.6);
                        c.pt(ParticleTypes.HEART, eye, 22, 1.4);
                        c.dust(tp, 26, 0.8, 1.5f);
                        c.snd("entity.evoker.cast_spell", 1.2f, 1.5f);
                        c.hitSector(c.yaw, 55, 15.0, 3f, true, 0, 0, st(StatusEffects.WEAKNESS, 6.0), st(StatusEffects.SLOWNESS, 5.0, 1), st(StatusEffects.NAUSEA, 4.0));
                    }
                    if (t == 26) {
                        c.ringBurst(c.gOrigin(), 0.6f, 2.6f, 18, 30f);
                        c.orbitFx(SH_SPECIAL, c.gOrigin().add(0, 1.0, 0), 1.5, 0.2, 0.45f, 20, 0.0, 0.2, 2);
                    }
                }));
        d.add(new SkillDef("妖狐火", 8, 36, 0, 24, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 8f)) * (1f - smooth(clamp01((t - 26) / 10f)));
                    o.pitch = 6f * env;
                    o.fwd = c.S(0.25) * env;
                    return o;
                })
                .effect((c, t) -> {
                    int[] fires = {8, 13, 18};
                    for (int k = 0; k < fires.length; k++) {
                        if (t == fires[k]) {
                            Vec3d from = c.point(c.S(0.5), (k - 1) * c.S(0.35), c.S(0.55) + 0.8);
                            Vec3d tg = c.target.getPos().add(0, c.target.getHeight() * 0.45, 0);
                            int fly = 9;
                            Vec3d vel = tg.subtract(from).multiply(1.0 / fly);
                            c.orbFx(from, vel, 0.95f, 0.8f, fly + 1, 0);
                            c.arc(SH_SPECIAL, from, 0.5f, 1.1f, 8, 0f);
                            c.pt(ParticleTypes.SOUL_FIRE_FLAME, from, 8, 0.3);
                            final Vec3d hitPos = tg;
                            c.at(fly, () -> {
                                c.hitCircle(hitPos, 2.6, 4.5f, true, 0.3, 0.1, st(StatusEffects.WEAKNESS, 3.0));
                                c.ground(SH_RING, groundAt(c.w, hitPos), 0.6f, 3.0f, 16, 20f);
                                c.arc(SH_SPECIAL, hitPos, 0.9f, 1.9f, 14, 30f);
                                c.specialArc(hitPos, 1.0f, 2.0f, 14, -20f);
                                c.pt(ParticleTypes.FLAME, hitPos, 18, 0.9);
                                c.pt(ParticleTypes.SOUL_FIRE_FLAME, hitPos, 14, 0.8);
                                c.dust(hitPos, 20, 0.9, 1.4f);
                                c.sndAt(hitPos, "douluo:skill_fire", 1.1f, 1.4f);
                            });
                            c.snd("entity.blaze.shoot", 1.2f, 1.5f);
                        }
                    }
                }));
        d.add(new SkillDef("狐影迷踪", 10, 32, 0, 18, false)
                .motion(mGlide(6, 16, 0.3, -0.75, 0.0, 0.0, 0.0, 0.2, 14f))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_agile", 1.2f, 1.2f);
                    }
                    if (t >= 4 && t <= 16 && t % 2 == 0) {
                        Vec3d p = c.point(c.S(0.3 - 1.05 * smooth((t - 6) / 10f)), -(t % 4 == 0 ? 0.5 : -0.5), 1.1);
                        c.arc(SH_SPECIAL, p, 0.5f, 0.9f, 10, 24f);
                        c.pt(ParticleTypes.HEART, p, 3, 0.3);
                    }
                    if (t == 16) {
                        Vec3d tg = groundAt(c.w, c.target.getPos());
                        c.ground(SH_RING, tg, 0.6f, 3.4f, 18, 22f);
                        c.specialGround(tg, 0.6f, 2.6f, 18, 0f);
                        c.arc(SH_SLASH, tg.add(0, 1.2, 0), 1.4f, 2.5f, 12, 30f);
                        c.dust(tg.add(0, 1.1, 0), 22, 1.0, 1.3f);
                        c.snd("entity.player.attack.sweep", 1.5f, 1.4f);
                        c.hitCircle(tg, 3.3, 9f, false, 0.6, 0.3, st(StatusEffects.SLOWNESS, 2.0));
                    }
                }));
        d.add(new SkillDef("九尾天狐·真身", 22, 64, 0, 24, true)
                .motion(mRise(6, 48, 0.8, 24f, -8f, 10))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:true_body", 1.4f, 1.1f);
                        c.ringBurst(g, 0.8f, 5.0f, 22, 18f);
                    }
                    if (t == 10) {
                        c.ground(SH_CIRCLE, g, 1.6f, 10.6f, 52, 8f);
                        c.specialGround(g, 1.8f, 9.6f, 52, -12f);
                        c.orbitFx(SH_SPECIAL, g.add(0, 1.8, 0), 3.1, 0.3, 0.62f, 54, 0.0, 0.09, 9);
                        c.orbitFx(SH_ORB, g.add(0, 2.0, 0), 2.2, 0.2, 0.34f, 54, 0.35, -0.14, 6);
                        c.selfBuff(12.0, 0, StatusEffects.SPEED, StatusEffects.STRENGTH);
                        c.snd("entity.evoker.cast_spell", 1.4f, 1.0f);
                    }
                    if (t == 28) {
                        c.ground(SH_RING, g, 1.6f, 11.4f, 26, 24f);
                        c.ground(SH_RING, g, 1.0f, 8.2f, 22, -26f);
                        c.arc(SH_SPECIAL, g.add(0, 1.6, 0), 2.2f, 5.4f, 18, 30f);
                        c.pt(ParticleTypes.HEART, g.add(0, 1.8, 0), 36, 3.2);
                        c.pt(ParticleTypes.ENCHANT, g.add(0, 1.6, 0), 60, 3.6);
                        c.dust(g.add(0, 2.0, 0), 60, 3.6, 1.8f);
                        c.snd("entity.generic.explode", 1.4f, 1.3f);
                        c.hitCircle(g, 8.2, 10f, true, 1.0, 0.4, st(StatusEffects.WEAKNESS, 5.0, 0));
                    }
                }));
    }

    // ---- 6 邪月（银蓝 · 月刃）: 月刃回旋 / 双月连斩 / 月影步 / 血月降临[狂暴]
    private static void buildXieYue() {
        BossDef d = def("xie_yue", "邪月", 0.48, 0.96f, 1.0, Formatting.BLUE, 168, 196, 255, 5650, 1.0f);
        d.add(new SkillDef("月刃回旋", 7, 38, 0, 24, false)
                .motion(mThrust(8, 14, 0.45, 8f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_metal", 1.3f, 1.25f);
                    }
                    if (t == 12) {
                        Vec3d from = c.point(c.S(0.6), 0, 1.3);
                        for (int i = 0; i < 4; i++) {
                            double dd = i * 3.6;
                            int due = 12 + i * 5;
                            Vec3d pp = from.add(c.fwd.multiply(dd));
                            c.arc(SH_SPECIAL, pp, 1.2f, 2.0f, 12, 55f);
                            c.arc(SH_SLASH, pp.subtract(c.fwd.multiply(0.8)), 1.0f, 1.7f, 10, 40f);
                            c.pt(ParticleTypes.END_ROD, pp, 8, 0.6);
                            c.dust(pp, 12, 0.7, 1.1f);
                            c.at(i * 5, () -> {
                                c.hitCircle(pp, 2.5, 8f, false, 0.5, 0.2);
                                c.sndAt(pp, "entity.player.attack.sweep", 1.3f, 1.6f);
                            });
                        }
                        c.snd("item.trident.throw", 1.2f, 1.4f);
                    }
                    if (t == 16) {
                        c.ringBurst(g, 0.6f, 3.2f, 18, 26f);
                    }
                }));
        d.add(new SkillDef("双月连斩", 9, 36, 0, 16, false)
                .motion(mDash(8, 12, 22, 0.65, 8f, 10f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_agile", 1.2f, 1.1f);
                    }
                    if (t == 12) {
                        c.arc(SH_SLASH, c.point(c.S(0.55), 0, 1.3), 1.9f, 3.0f, 14, 46f);
                        c.arc(SH_SPECIAL, c.point(c.S(0.55), 0, 1.3), 1.6f, 2.6f, 14, -50f);
                        c.pt(ParticleTypes.SWEEP_ATTACK, c.point(c.S(0.55), 0, 1.3), 6, 0.6);
                        c.snd("entity.player.attack.sweep", 1.5f, 1.3f);
                        c.hitSector(c.yaw, 72, 5.8, 6.5f, false, 0.45, 0.1);
                    }
                    if (t == 20) {
                        c.arc(SH_SLASH, c.point(c.S(-0.5), 0, 1.35), 1.9f, 3.1f, 14, -46f);
                        c.arc(SH_SPECIAL, c.point(c.S(-0.5), 0, 1.35), 1.6f, 2.7f, 14, 50f);
                        c.ground(SH_RING, g, 0.8f, 4.6f, 18, 20f);
                        c.pt(ParticleTypes.SWEEP_ATTACK, c.point(c.S(-0.5), 0, 1.35), 6, 0.6);
                        c.snd("entity.player.attack.sweep", 1.6f, 1.05f);
                        c.hitSector(c.yaw, 96, 6.4, 6.5f, false, 0.6, 0.15);
                    }
                }));
        d.add(new SkillDef("月影步", 12, 30, 0, 18, false)
                .motion(mGlide(6, 16, -0.5, 0.9, 0.0, 0.0, 0.0, 0.25, 12f))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_agile", 1.2f, 1.3f);
                    }
                    if (t >= 4 && t <= 16 && t % 2 == 0) {
                        Vec3d p = c.point(c.S(-0.5 + 1.4 * smooth((t - 6) / 10f)), 0, 1.1);
                        c.arc(SH_ORB, p, 0.5f, 0.35f, 8, 30f);
                        c.dust(p, 8, 0.35, 1.0f);
                    }
                    if (t == 16) {
                        Vec3d land = groundAt(c.w, c.point(c.S(0.9), 0, 0));
                        c.ground(SH_RING, land, 0.6f, 3.6f, 18, 24f);
                        c.specialGround(land, 0.6f, 3.0f, 18, 0f);
                        c.arc(SH_SPECIAL, land.add(0, 1.3, 0), 1.3f, 2.2f, 12, 50f);
                        c.pt(ParticleTypes.END_ROD, land.add(0, 1.2, 0), 14, 0.8);
                        c.snd("entity.player.attack.strong", 1.4f, 1.2f);
                        c.hitCircle(land, 3.4, 8f, false, 0.35, 0.1, st(StatusEffects.SLOWNESS, 2.0));
                    }
                }));
        d.add(new SkillDef("血月降临", 20, 72, 0, 26, true)
                .motion(mRise(6, 54, 1.1, 0f, -10f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_shadow", 1.6f, 0.7f);
                        c.snd("douluo:true_body", 1.2f, 1.25f);
                    }
                    if (t == 12) {
                        c.ground(SH_CIRCLE, g, 1.8f, 11.0f, 56, 10f);
                        c.specialGround(g, 2.0f, 9.4f, 56, -14f);
                        c.specialArc(g.add(0, 3.4, 0), 2.6f, 5.2f, 40, 28f);
                        c.orbitFx(SH_SPECIAL, g.add(0, 2.2, 0), 3.4, 0.4, 0.55f, 52, 0.0, 0.1, 3);
                    }
                    if (t >= 18 && t < 54 && (t - 18) % 9 == 0) {
                        Vec3d p = groundAt(c.w, c.target.getPos());
                        c.telegraph(p, 2.2, 10);
                        c.at(8, () -> {
                            c.arc(SH_SPECIAL, p.add(0, 1.3, 0), 1.4f, 2.4f, 12, 56f);
                            c.ground(SH_RING, p, 0.6f, 3.2f, 16, 26f);
                            c.pt(ParticleTypes.DAMAGE_INDICATOR, p.add(0, 1.2, 0), 20, 1.0);
                            c.dust(p.add(0, 1.0, 0), 24, 1.0, 1.3f);
                            c.sndAt(p, "entity.player.attack.sweep", 1.3f, 0.9f);
                            c.hitCircle(p, 2.4, 5f, false, 0.2, 0.1, st(StatusEffects.SLOWNESS, 2.0));
                        });
                    }
                    if (t == 54) {
                        c.ground(SH_RING, g, 1.4f, 11.6f, 24, 28f);
                        c.ground(SH_RING, g, 1.0f, 8.6f, 20, -28f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, g.add(0, 1.2, 0), 2, 1.4);
                        c.snd("entity.generic.explode", 1.5f, 1.0f);
                        c.hitCircle(g, 8.0, 10f, true, 0.9, 0.35, st(StatusEffects.WEAKNESS, 5.0, 0));
                    }
                }));
    }

    // ---- 7 焱（橙红 · 火焰领主）: 炎爆弹 / 熔岩喷发 / 烈焰风暴 / 火焰领主·真身[狂暴]
    private static void buildYan() {
        BossDef d = def("yan", "焱", 0.49, 0.98f, 1.0, Formatting.RED, 255, 124, 44, 5660, 1.0f);
        d.add(new SkillDef("炎爆弹", 6, 32, 0, 24, false)
                .motion(mThrust(8, 14, 0.35, 10f))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_fire", 1.3f, 1.1f);
                    }
                    if (t == 10) {
                        Vec3d from = c.point(c.S(0.5), 0, 1.2);
                        Vec3d tg = c.target.getPos().add(0, c.target.getHeight() * 0.45, 0);
                        int fly = 11;
                        Vec3d vel = tg.subtract(from).multiply(1.0 / fly);
                        c.orbFx(from, vel, 1.15f, 1.0f, fly + 1, 0.0);
                        c.arc(SH_SPECIAL, from, 0.7f, 1.3f, 9, 0f);
                        c.pt(ParticleTypes.FLAME, from, 12, 0.4);
                        c.snd("entity.blaze.shoot", 1.4f, 1.0f);
                        final Vec3d hp = tg;
                        c.at(fly, () -> {
                            Vec3d gp = groundAt(c.w, hp);
                            c.ground(SH_CIRCLE, gp, 0.8f, 6.8f, 22, 10f);
                            c.ground(SH_RING, gp, 0.6f, 7.6f, 20, 24f);
                            c.ground(SH_RING, gp, 0.4f, 4.8f, 16, -26f);
                            c.arc(SH_SPECIAL, hp, 1.6f, 2.8f, 14, 30f);
                            c.pt(ParticleTypes.EXPLOSION_EMITTER, hp, 1, 0.6);
                            c.pt(ParticleTypes.FLAME, hp, 40, 2.6);
                            c.pt(ParticleTypes.LAVA, hp, 14, 1.6);
                            c.dust(hp, 40, 2.6, 1.8f);
                            c.sndAt(hp, "entity.generic.explode", 1.6f, 1.1f);
                            c.hitCircle(gp, 3.6, 8f, true, 0.5, 0.2, st(StatusEffects.WEAKNESS, 0.0));
                            for (ServerPlayerEntity sp : nearPlayers(c.w, gp, 3.8)) {
                                sp.setOnFireFor(5);
                            }
                        });
                    }
                }));
        d.add(new SkillDef("熔岩喷发", 11, 52, 0, 26, false)
                .motion(mSlam(14, 20, 0.3, 0.0, -8f, 16f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_fire", 1.4f, 0.85f);
                    }
                    if (t == 20) {
                        c.ground(SH_CIRCLE, g, 1.4f, 6.6f, 20, 10f);
                        c.ground(SH_RING, g, 1.2f, 7.4f, 20, 24f);
                        c.pt(ParticleTypes.FLAME, g.add(c.fwd.multiply(0.8)).add(0, 0.6, 0), 26, 1.2);
                        c.snd("entity.generic.explode", 1.2f, 1.2f);
                        c.hitCircle(g, 3.6, 6f, true, 0.3, 0.15, st(StatusEffects.WEAKNESS, 0.0));
                    }
                    if (t >= 22 && t < 46 && (t - 22) % 6 == 0) {
                        int i = (t - 22) / 6;
                        Vec3d p = c.point(c.S(0.6 + i * 0.72), 0, 0);
                        Vec3d gp = groundAt(c.w, p);
                        c.telegraph(gp, 1.8, 8);
                        c.at(7, () -> {
                            c.pillarFx(gp, 1.9f, 4.6f, 20);
                            c.spikeFx(gp, i * 23f, 0.9f, 2.4f, 18);
                            c.ground(SH_RING, gp, 0.6f, 3.4f, 16, 20f);
                            c.pt(ParticleTypes.FLAME, gp.add(0, 0.8, 0), 26, 1.2);
                            c.pt(ParticleTypes.LAVA, gp.add(0, 0.8, 0), 12, 1.0);
                            c.dust(gp.add(0, 1.0, 0), 26, 1.2, 1.5f);
                            c.sndAt(gp, "entity.blaze.shoot", 1.3f, 0.8f);
                            c.hitCircle(gp, 2.2, 5f, true, 0.2, 0.2, st(StatusEffects.WEAKNESS, 0.0));
                            for (ServerPlayerEntity sp : nearPlayers(c.w, gp, 2.4)) {
                                sp.setOnFireFor(3);
                            }
                        });
                    }
                }));
        d.add(new SkillDef("烈焰风暴", 15, 72, 0, 14, false)
                .motion(mSpin(1.5f, 0.25, 4f, 10))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_fire", 1.5f, 0.9f);
                    }
                    if (t == 8) {
                        c.ground(SH_CIRCLE, g, 1.8f, 7.6f, 60, 12f);
                        c.ground(SH_RING, g, 1.6f, 8.4f, 56, -24f);
                        c.orbitFx(SH_SLASH, g.add(0, 1.5, 0), 3.0, 0.2, 0.72f, 56, 0.0, 0.16, 4);
                        c.orbitFx(SH_ORB, g.add(0, 1.8, 0), 2.3, 0.3, 0.4f, 56, 0.2, -0.22, 4);
                    }
                    if (t >= 12 && t < 64 && (t - 12) % 10 == 0) {
                        c.hitCircle(g, 4.4, 2.4f, true, 0.1, 0.05, st(StatusEffects.WEAKNESS, 0.0));
                        c.ground(SH_RING, g, 2.0f, 5.2f, 14, 22f);
                        for (ServerPlayerEntity sp : nearPlayers(c.w, g, 4.6)) {
                            sp.setOnFireFor(3);
                        }
                        if (t % 20 == 12) {
                            c.snd("entity.blaze.shoot", 1.3f, 0.9f);
                        }
                    }
                    if (t >= 12 && t < 64 && t % 3 == 0) {
                        double a = t * 0.4;
                        c.pt(ParticleTypes.FLAME, g.add(Math.cos(a) * 3.6, 1.2 + Math.sin(a * 1.7) * 0.6, Math.sin(a) * 3.6), 5, 0.45);
                        c.pt(ParticleTypes.SOUL_FIRE_FLAME, g.add(Math.cos(-a) * 2.6, 1.4, Math.sin(-a) * 2.6), 4, 0.4);
                    }
                }));
        d.add(new SkillDef("火焰领主·真身", 22, 64, 0, 24, true)
                .motion(mRise(6, 50, 0.9, 20f, -10f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:true_body", 1.4f, 1.0f);
                        c.snd("douluo:skill_fire", 1.6f, 0.8f);
                    }
                    if (t == 10) {
                        c.ground(SH_CIRCLE, g, 2.0f, 11.0f, 54, 10f);
                        c.specialGround(g, 2.2f, 9.8f, 54, -12f);
                        c.orbitFx(SH_SPECIAL, g.add(0, 2.4, 0), 3.0, 0.3, 0.7f, 54, 0.0, 0.1, 4);
                        c.orbitFx(SH_ORB, g.add(0, 1.8, 0), 4.0, 0.2, 0.42f, 54, 0.5, -0.12, 6);
                        c.selfBuff(12.0, 1, StatusEffects.STRENGTH, StatusEffects.RESISTANCE);
                    }
                    if (t >= 14 && t < 50 && (t - 14) % 6 == 0) {
                        int i = (t - 14) / 6;
                        double a = i * Math.PI / 3 + 0.3;
                        Vec3d gp = groundAt(c.w, g.add(Math.cos(a) * c.S(0.95), 0, Math.sin(a) * c.S(0.95)));
                        c.at(0, () -> {
                            c.pillarFx(gp, 2.0f, 5.6f, 24);
                            c.spikeFx(gp, i * 30f, 1.0f, 2.8f, 20);
                            c.pt(ParticleTypes.FLAME, gp.add(0, 1.0, 0), 24, 1.3);
                            c.sndAt(gp, "entity.blaze.shoot", 1.2f, 0.75f);
                        });
                    }
                    if (t == 50) {
                        c.ground(SH_RING, g, 1.6f, 12.0f, 26, 28f);
                        c.ground(SH_RING, g, 1.2f, 8.4f, 22, -26f);
                        c.arc(SH_SPECIAL, g.add(0, 1.8, 0), 2.4f, 5.8f, 18, 34f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, g.add(0, 1.4, 0), 3, 2.0);
                        c.pt(ParticleTypes.FLAME, g.add(0, 1.4, 0), 60, 4.2);
                        c.dust(g.add(0, 1.8, 0), 70, 4.0, 2.0f);
                        c.snd("entity.generic.explode", 1.8f, 0.85f);
                        c.hitCircle(g, 8.6, 11f, true, 0.9, 0.3, st(StatusEffects.WEAKNESS, 0.0));
                        for (ServerPlayerEntity sp : nearPlayers(c.w, g, 8.8)) {
                            sp.setOnFireFor(5);
                        }
                    }
                }));
    }

    // ---- 8 古榕 骨斗罗（骨白幽紫 · 骨龙）: 骨刺地突 / 骨龙摆尾 / 骨龙咆哮 / 万骨穿心
    private static void buildGuRong() {
        BossDef d = def("gu_rong", "古榕", 0.49, 0.98f, 1.0, Formatting.GRAY, 206, 202, 232, 5670, 0.9f);
        d.add(new SkillDef("骨刺地突", 7, 38, 0, 18, false)
                .motion(mSlam(12, 18, 0.25, 0.2, -8f, 15f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.snd("douluo:skill_metal", 1.2f, 0.7f);
                    }
                    if (t == 16) {
                        c.telegraph(tg, 2.4, 8);
                    }
                    if (t == 18) {
                        for (int i = 0; i < 7; i++) {
                            Vec3d pp = tg.add(c.fwd.multiply(-i * 1.35));
                            c.spikeFx(pp, c.yaw + 18f, 0.95f, 2.0f + (i % 3) * 0.7f, 20);
                            if (i % 2 == 0) {
                                c.ground(SH_RING, pp, 0.4f, 2.2f, 14, 16f);
                            }
                        }
                        c.pt(ParticleTypes.LARGE_SMOKE, tg.add(0, 0.5, 0), 20, 1.8);
                        c.pt(ParticleTypes.WHITE_ASH, tg.add(0, 0.8, 0), 24, 2.0);
                        c.dust(tg.add(0, 0.9, 0), 24, 1.8, 1.3f);
                        c.snd("entity.ravager.attack", 1.4f, 1.2f);
                        c.hitLine(tg.add(c.fwd.multiply(1.5)), tg.add(c.fwd.multiply(-8.1)), 4.4, 9f, false, 0.7, 0.35, st(StatusEffects.SLOWNESS, 2.5));
                    }
                }));
        d.add(new SkillDef("骨龙摆尾", 8, 38, 0, 12, false)
                .motion(mSpin(1f, 0.35, 8f, 8))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_dragon", 1.6f, 1.2f);
                    }
                    if (t == 6) {
                        c.specialArc(g.add(0, 2.6, 0), 1.8f, 4.2f, 22, 0f);
                    }
                    if (t == 15) {
                        c.ground(SH_RING, g, 2.0f, 10.0f, 24, 24f);
                        c.ground(SH_CIRCLE, g, 1.6f, 7.6f, 22, -8f);
                        for (int i = 0; i < 5; i++) {
                            double a = i * Math.PI * 2 / 5 + 0.4;
                            c.arc(SH_SLASH, g.add(Math.cos(a) * 3.2, 2.4, Math.sin(a) * 3.2), 2.2f, 4.4f, 16, 38f);
                        }
                        c.pt(ParticleTypes.WHITE_ASH, g.add(0, 2.0, 0), 30, 3.4);
                        c.dust(g.add(0, 2.0, 0), 36, 3.6, 1.6f);
                        c.snd("entity.player.attack.sweep", 1.7f, 0.8f);
                        c.hitCircle(g, 8.6, 10f, false, 1.25, 0.5, st(StatusEffects.WEAKNESS, 3.0));
                    }
                }));
        d.add(new SkillDef("骨龙咆哮", 13, 46, 0, 22, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 12f)) * (1f - smooth(clamp01((t - 30) / 14f)));
                    o.pitch = -16f * env;
                    o.up = c.S(0.15) * env;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:boss_roar_dragon", 1.8f, 0.85f);
                    }
                    if (t == 6) {
                        c.specialArc(g.add(c.fwd.multiply(c.S(0.3))).add(0, 3.3, 0), 2.6f, 5.0f, 34, 0f);
                        c.pt(ParticleTypes.SOUL, g.add(0, 3.0, 0), 22, 1.6);
                    }
                    if (t == 16) {
                        c.ground(SH_RING, g, 1.6f, 11.0f, 24, 22f);
                        c.ground(SH_CIRCLE, g, 2.4f, 8.4f, 24, -6f);
                        for (int i = -2; i <= 2; i++) {
                            c.arc(SH_SLASH, c.point(c.S(1.2), i * 1.1, 1.6), 2.0f, 4.2f, 18, i * 14f);
                        }
                        c.pt(ParticleTypes.SONIC_BOOM, c.eye().add(c.fwd.multiply(c.S(0.5))), 1, 0.1);
                        c.pt(ParticleTypes.WHITE_ASH, c.eye().add(c.fwd.multiply(c.S(0.9))), 26, 1.8);
                        c.dust(c.eye().add(c.fwd.multiply(c.S(0.9))), 30, 2.0, 1.5f);
                        c.snd("entity.warden.sonic_boom", 1.8f, 0.8f);
                        c.hitSector(c.yaw, 62, 11.0, 7f, true, 1.2, 0.4, st(StatusEffects.WEAKNESS, 5.0), st(StatusEffects.SLOWNESS, 3.0));
                    }
                }));
        d.add(new SkillDef("万骨穿心", 16, 64, 0, 26, false)
                .motion(mRise(6, 52, 0.8, 0f, -10f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_shadow", 1.4f, 0.8f);
                    }
                    if (t == 12) {
                        c.ground(SH_CIRCLE, g, 1.4f, 9.0f, 50, 8f);
                        c.orbitFx(SH_SPIKE, g.add(0, 1.4, 0), 2.6, 0.3, 0.66f, 50, 0.0, 0.11, 5);
                    }
                    if (t >= 16 && t < 54 && (t - 16) % 7 == 0) {
                        int i = (t - 16) / 7;
                        Vec3d p = groundAt(c.w, c.target.getPos().add((i % 2 == 0 ? 1.0 : -1.0), 0, (i % 3 - 1) * 0.8));
                        c.telegraph(p, 1.7, 10);
                        c.at(9, () -> {
                            c.spikeFx(p, i * 37f, 0.9f, 2.8f, 18);
                            c.ground(SH_RING, p, 0.5f, 2.8f, 14, 20f);
                            c.pt(ParticleTypes.WHITE_ASH, p.add(0, 0.8, 0), 16, 0.9);
                            c.dust(p.add(0, 0.8, 0), 16, 0.9, 1.2f);
                            c.sndAt(p, "entity.arrow.hit", 1.3f, 1.1f);
                            c.hitCircle(p, 2.0, 4.5f, false, 0.25, 0.15, st(StatusEffects.WEAKNESS, 0.0));
                        });
                    }
                }));
    }

    // ---- 9 唐昊 昊天斗罗（金色 · 昊天锤）: 乱披风锤法 / 大须弥锤 / 昊天护体 / 锤震山河
    private static void buildTangHao() {
        BossDef d = def("tang_hao", "唐昊", 0.51, 1.02f, 1.0, Formatting.GOLD, 226, 176, 64, 5680, 0.8f);
        int[] hits = {14, 26, 38, 50};
        float[] yaws = {72f, -72f, 84f, -84f};
        float[] pitches = {16f, 16f, 20f, 22f};
        d.add(new SkillDef("乱披风锤法", 10, 66, 0, 10, false)
                .motion(mCombo(hits, 0.55, 10f, yaws, pitches))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_metal", 1.3f, 0.9f);
                    }
                    for (int i = 0; i < hits.length; i++) {
                        if (t == hits[i]) {
                            float side = i % 2 == 0 ? 1f : -1f;
                            Vec3d hp = c.point(c.S(0.62), side * c.S(0.35), 1.2 + (i % 2) * 0.25);
                            c.specialArc(hp, 1.7f, 2.7f + i * 0.1f, 13, side * 48f);
                            c.arc(SH_SLASH, hp, 1.5f, 2.4f, 12, side * 40f);
                            c.ground(SH_RING, groundAt(c.w, hp), 0.6f, 2.8f, 14, side * 18f);
                            c.pt(ParticleTypes.SWEEP_ATTACK, hp, 5, 0.5);
                            c.dust(hp, 18, 0.9, 1.3f);
                            c.snd("entity.player.attack.strong", 1.5f, 1.0f + i * 0.06f);
                            c.snd("item.shield.block", 1.0f, 0.9f);
                            c.hitSector(c.yaw + (i % 2 == 0 ? 0 : 0), 66, 5.8, 4.5f, false, 0.45, 0.1);
                        }
                    }
                    if (t == 60) {
                        c.ringBurst(g, 0.6f, 4.0f, 18, 20f);
                    }
                }));
        d.add(new SkillDef("大须弥锤", 16, 74, 0, 26, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float up = smooth(clamp01((t - 6) / 18f)) * (1f - smooth(clamp01((t - 46) / 14f)));
                    o.up = c.S(0.5) * up;
                    o.pitch = -12f * up;
                    float swing = smooth(clamp01((t - 36) / 12f)) * (1f - smooth(clamp01((t - 56) / 12f)));
                    o.fwd = c.S(0.35) * swing;
                    o.pitch += 28f * swing;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    Vec3d tg = groundAt(c.w, c.target.getPos().add(c.target.getVelocity().multiply(8)));
                    if (t == 0) {
                        c.snd("douluo:skill_metal", 1.5f, 0.6f);
                    }
                    if (t == 24) {
                        c.telegraph(tg, 5.2, 26);
                        c.specialArc(c.point(0, 0, 3.4), 3.2f, 5.4f, 40, 10f);
                        c.ringBurst(g, 0.8f, 4.0f, 20, 12f);
                        c.snd("douluo:true_body", 1.0f, 1.2f);
                    }
                    if (t == 40) {
                        c.specialArc(tg.add(0, 3.6, 0), 4.6f, 1.2f, 14, -60f);
                        c.beamFx(c.point(0, 0, 4.2), tg.add(0, 0.4, 0), 1.1f, 10);
                    }
                    if (t == 50) {
                        c.ground(SH_CIRCLE, tg, 2.0f, 10.4f, 32, 8f);
                        c.ground(SH_RING, tg, 1.6f, 12.0f, 28, -22f);
                        c.ground(SH_RING, tg, 1.0f, 8.0f, 24, 24f);
                        c.specialGround(tg, 2.2f, 9.6f, 32, 0f);
                        c.arc(SH_SPECIAL, tg.add(0, 3.0, 0), 2.8f, 6.0f, 18, 0f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, tg.add(0, 1.0, 0), 2, 1.8);
                        c.pt(ParticleTypes.CRIT, tg.add(0, 1.0, 0), 50, 4.0);
                        c.dust(tg.add(0, 1.4, 0), 70, 4.4, 2.2f);
                        c.snd("entity.generic.explode", 2.0f, 0.7f);
                        c.snd("entity.iron_golem.step", 1.8f, 0.5f);
                        c.hitCircle(tg, 6.2, 16f, false, 1.3, 0.6, st(StatusEffects.SLOWNESS, 4.0, 1));
                    }
                }));
        d.add(new SkillDef("昊天护体", 18, 36, 0, 16, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 8f)) * (1f - smooth(clamp01((t - 26) / 10f)));
                    o.yaw = 360f * env;
                    o.up = c.S(0.15) * env;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 4) {
                        c.selfBuff(10.0, 1, StatusEffects.RESISTANCE, StatusEffects.ABSORPTION, StatusEffects.STRENGTH);
                        c.ground(SH_CIRCLE, g, 1.2f, 4.2f, 46, 10f);
                        c.ringBurst(g, 0.8f, 3.8f, 24, 20f);
                        c.orbitFx(SH_SPECIAL, g.add(0, 1.6, 0), 2.2, 0.2, 0.6f, 46, 0.0, 0.14, 3);
                        c.orbitFx(SH_ORB, g.add(0, 1.4, 0), 1.6, 0.3, 0.3f, 46, 0.6, -0.18, 4);
                        c.pt(ParticleTypes.ENCHANT, g.add(0, 1.4, 0), 40, 2.0);
                        c.dust(g.add(0, 1.4, 0), 40, 2.0, 1.6f);
                        c.snd("block.beacon.activate", 1.3f, 1.1f);
                    }
                }));
        d.add(new SkillDef("锤震山河", 12, 48, 0, 14, false)
                .motion(mSlam(16, 22, 0.7, 0.0, -14f, 18f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.telegraph(g, 8.0, 24);
                        c.snd("douluo:skill_metal", 1.5f, 0.75f);
                    }
                    if (t == 22) {
                        c.ground(SH_CIRCLE, g, 2.4f, 15.6f, 34, 8f);
                        c.ground(SH_RING, g, 2.0f, 16.6f, 30, -18f);
                        c.ground(SH_RING, g, 1.2f, 11.0f, 26, 22f);
                        c.arc(SH_SPECIAL, g.add(0, 2.6, 0), 2.8f, 6.2f, 18, 0f);
                        for (int i = 0; i < 8; i++) {
                            double a = i * Math.PI / 4 + 0.2;
                            Vec3d sp = g.add(Math.cos(a) * 4.2, 0, Math.sin(a) * 4.2);
                            c.spikeFx(sp, (float) Math.toDegrees(a), 1.3f, 2.4f + (i % 3) * 0.6f, 18);
                        }
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, g.add(0, 0.8, 0), 3, 2.2);
                        c.dust(g.add(0, 1.2, 0), 70, 5.4, 2.2f);
                        c.snd("entity.generic.explode", 2.0f, 0.72f);
                        c.hitCircle(g, 9.4, 11f, false, 1.4, 0.6, st(StatusEffects.SLOWNESS, 4.0, 1));
                    }
                }));
    }

    // ---- 10 波塞西 海神斗罗（海蓝金 · 海神三叉戟）: 海神三叉戟 / 潮汐巨浪 / 海神之光 / 沧海领域
    private static void buildBoSaiXi() {
        BossDef d = def("bo_sai_xi", "波塞西", 0.5, 1.0f, 1.0, Formatting.AQUA, 88, 184, 255, 5690, 0.95f);
        d.add(new SkillDef("海神三叉戟", 7, 36, 0, 20, false)
                .motion(mThrust(10, 16, 0.6, 14f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.snd("douluo:skill_lightning", 1.3f, 1.1f);
                    }
                    if (t == 14) {
                        c.specialArc(c.point(c.S(0.6), 0, 1.6), 2.2f, 3.4f, 20, 0f);
                        c.pt(ParticleTypes.END_ROD, c.point(c.S(0.6), 0, 1.6), 14, 0.5);
                    }
                    if (t == 16) {
                        Vec3d a = c.point(c.S(0.6), 0, 1.35);
                        Vec3d end = a.add(c.fwd.multiply(16.0));
                        c.beamFx(a, end, 0.95f, 14);
                        c.beamFx(a.add(0, 0.55, 0), end.add(0, 0.55, 0), 0.35f, 11);
                        c.beamFx(a.add(0, -0.55, 0), end.add(0, -0.55, 0), 0.35f, 11);
                        c.pt(ParticleTypes.CRIT, end, 30, 2.6);
                        c.pt(ParticleTypes.NAUTILUS, a, 12, 0.5);
                        c.dust(a.add(c.fwd.multiply(6.0)), 30, 2.2, 1.4f);
                        c.arc(SH_SLASH, end.add(0, 1.2, 0), 1.8f, 2.6f, 12, 30f);
                        c.snd("item.trident.thunder", 1.6f, 1.1f);
                        c.snd("entity.trident.return", 1.2f, 1.2f);
                        c.hitLine(a, end, 2.8, 10f, true, 0.6, 0.2, st(StatusEffects.SLOWNESS, 2.0));
                    }
                }));
        d.add(new SkillDef("潮汐巨浪", 11, 54, 0, 28, false)
                .motion(mSlam(12, 20, 0.4, 0.15, -10f, 15f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_support", 1.3f, 1.0f);
                    }
                    int[] waves = {18, 32};
                    for (int wv = 0; wv < waves.length; wv++) {
                        if (t == waves[wv]) {
                            Vec3d start = g.add(c.fwd.multiply(c.S(0.5)));
                            c.waveFx(start, c.yaw, 7.2f, 4.2f, 24, c.fwd.multiply(0.55));
                            c.ground(SH_RING, g, 1.2f, 5.2f, 16, 16f);
                            double[] ds = {3.0, 6.5, 10.0, 13.0};
                            for (double dd : ds) {
                                Vec3d pp = start.add(c.fwd.multiply(dd));
                                int delay = (int) Math.round(dd / 0.55) - 2;
                                c.at(delay, () -> {
                                    c.hitCircle(pp, 3.3, 7f, true, 0.4, 0.0, st(StatusEffects.SLOWNESS, 3.0, 1));
                                    c.waveFx(pp, c.yaw, 6.0f, 3.2f, 14, c.fwd.multiply(0.45));
                                    c.pt(ParticleTypes.SPLASH, pp.add(0, 1.2, 0), 26, 2.6);
                                    c.pt(ParticleTypes.BUBBLE, pp.add(0, 1.0, 0), 12, 1.8);
                                    c.sndAt(pp, "entity.generic.splash", 1.3f, 0.9f);
                                });
                            }
                        }
                    }
                }));
        d.add(new SkillDef("海神之光", 15, 58, 0, 28, false)
                .motion(mRise(6, 44, 0.55, 0f, -8f, 10))
                .effect((c, t) -> {
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.telegraph(tg, 3.2, 34);
                        c.snd("douluo:skill_holy", 1.4f, 1.1f);
                    }
                    if (t == 34) {
                        c.pillarFx(tg, 3.0f, 12.0f, 22);
                        c.ground(SH_CIRCLE, tg, 1.4f, 6.6f, 26, 10f);
                        c.ground(SH_RING, tg, 0.8f, 7.2f, 22, 26f);
                        c.ground(SH_RING, tg, 0.6f, 4.6f, 18, -26f);
                        c.arc(SH_SPECIAL, tg.add(0, 1.6, 0), 2.0f, 3.2f, 16, 0f);
                        c.pt(ParticleTypes.END_ROD, tg.add(0, 2.0, 0), 40, 1.6);
                        c.pt(ParticleTypes.NAUTILUS, tg.add(0, 1.2, 0), 16, 1.4);
                        c.dust(tg.add(0, 1.4, 0), 46, 2.4, 1.6f);
                        c.snd("block.beacon.activate", 1.5f, 1.4f);
                        c.snd("entity.lightning_bolt.thunder", 1.4f, 1.3f);
                        c.hitCircle(tg, 3.4, 11f, true, 0.3, 0.2, st(StatusEffects.WEAKNESS, 3.0));
                        c.boss.heal(10f);
                    }
                }));
        d.add(new SkillDef("沧海领域", 20, 82, 0, 20, false)
                .motion(mRise(8, 66, 0.5, 14f, -6f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_support", 1.6f, 0.85f);
                    }
                    if (t == 12) {
                        c.ground(SH_CIRCLE, g, 2.2f, 15.6f, 66, 8f);
                        c.specialGround(g, 2.6f, 14.0f, 66, -10f);
                        c.ground(SH_RING, g, 3.0f, 16.4f, 30, 14f);
                        c.orbitFx(SH_ORB, g.add(0, 1.2, 0), 5.2, 0.2, 0.44f, 64, 0.0, 0.1, 8);
                        c.orbitFx(SH_SLASH, g.add(0, 2.0, 0), 3.4, 0.3, 0.76f, 64, 0.0, -0.07, 3);
                    }
                    if (t >= 16 && t < 74 && (t - 16) % 15 == 0) {
                        c.hitCircle(g, 8.2, 3.4f, true, 0, 0.0, st(StatusEffects.SLOWNESS, 3.0, 0));
                        c.ground(SH_RING, g, 3.6f, 9.6f, 18, 20f);
                        c.pt(ParticleTypes.BUBBLE, g.add(0, 1.2, 0), 16, 5.0);
                        c.sndAt(g, "entity.generic.splash", 1.4f, 0.8f);
                    }
                    if (t >= 16 && t < 74 && t % 4 == 0) {
                        double a = t * 0.2;
                        c.pt(ParticleTypes.NAUTILUS, g.add(Math.cos(a) * 6.0, 1.4, Math.sin(a) * 6.0), 3, 0.5);
                        c.pt(ParticleTypes.SPLASH, g.add(Math.cos(-a) * 4.0, 0.6, Math.sin(-a) * 4.0), 4, 0.6);
                    }
                }));
    }

    // ---- 11 唐晨 杀戮之王（暗红 · 修罗）: 修罗斩 / 杀神领域 / 血色三连斩 / 修罗真身[狂暴]
    private static void buildTangChen() {
        BossDef d = def("tang_chen", "唐晨", 0.5, 1.0f, 1.0, Formatting.DARK_RED, 200, 34, 48, 5700, 0.7f);
        d.add(new SkillDef("修罗斩", 6, 34, 0, 22, false)
                .motion(mThrust(8, 14, 0.5, 12f))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_shadow", 1.3f, 0.9f);
                    }
                    if (t == 12) {
                        Vec3d hp = c.point(c.S(0.7), 0, 1.25);
                        c.arc(SH_SLASH, hp, 2.2f, 3.2f, 14, 50f);
                        c.specialArc(hp, 1.9f, 3.0f, 14, -44f);
                    }
                    if (t == 14) {
                        Vec3d a = c.point(c.S(0.7), 0, 1.2);
                        Vec3d end = a.add(c.fwd.multiply(15.0));
                        c.arc(SH_SPECIAL, a.add(c.fwd.multiply(2.2)), 2.0f, 3.4f, 16, 30f);
                        c.arc(SH_SPECIAL, a.add(c.fwd.multiply(5.6)), 1.8f, 3.0f, 14, 30f);
                        c.arc(SH_SPECIAL, a.add(c.fwd.multiply(9.0)), 1.5f, 2.6f, 12, 30f);
                        c.pt(ParticleTypes.DAMAGE_INDICATOR, a.add(c.fwd.multiply(3.0)), 16, 2.2);
                        c.dust(a.add(c.fwd.multiply(4.0)), 30, 3.0, 1.4f);
                        c.snd("entity.player.attack.sweep", 1.8f, 0.8f);
                        c.snd("douluo:skill_metal", 1.2f, 0.7f);
                        c.hitLine(a, end, 3.0, 10f, false, 0.6, 0.2, st(StatusEffects.WITHER, 2.0));
                    }
                }));
        d.add(new SkillDef("杀神领域", 16, 76, 0, 20, false)
                .motion(mSpin(0.5f, 0.3, 4f, 10))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_shadow", 1.6f, 0.7f);
                    }
                    if (t == 10) {
                        c.ground(SH_CIRCLE, g, 2.0f, 13.0f, 64, 6f);
                        c.specialGround(g, 2.4f, 11.6f, 64, -18f);
                        c.ground(SH_RING, g, 2.6f, 13.8f, 28, 18f);
                        c.orbitFx(SH_ORB, g.add(0, 1.0, 0), 4.6, 0.2, 0.42f, 62, 0.0, 0.16, 6);
                        c.orbitFx(SH_SPECIAL, g.add(0, 1.8, 0), 3.0, 0.3, 0.62f, 62, 0.0, -0.1, 3);
                    }
                    if (t >= 16 && t < 66 && (t - 16) % 10 == 0) {
                        Vec3d p = groundAt(c.w, c.target.getPos());
                        c.telegraph(p, 1.8, 10);
                        c.at(9, () -> {
                            c.pillarFx(p, 1.6f, 8.0f, 14);
                            c.arc(SH_SPECIAL, p.add(0, 1.3, 0), 1.3f, 2.2f, 12, 40f);
                            c.ground(SH_RING, p, 0.5f, 2.8f, 14, 24f);
                            c.pt(ParticleTypes.DAMAGE_INDICATOR, p.add(0, 1.2, 0), 16, 0.8);
                            c.dust(p.add(0, 1.0, 0), 20, 1.0, 1.3f);
                            c.sndAt(p, "entity.lightning_bolt.impact", 1.5f, 0.7f);
                            c.hitCircle(p, 2.3, 5.5f, false, 0.2, 0.1, st(StatusEffects.WITHER, 3.0));
                        });
                    }
                }));
        int[] hits = {12, 22, 32};
        float[] yaws = {66f, -66f, 0f};
        float[] pitches = {14f, 14f, 18f};
        d.add(new SkillDef("血色三连斩", 11, 48, 0, 16, false)
                .motion(mCombo(hits, 0.7, 9f, yaws, pitches))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_agile", 1.2f, 0.9f);
                    }
                    for (int i = 0; i < hits.length; i++) {
                        if (t == hits[i]) {
                            Vec3d hp = c.point(c.S(0.55), 0, 1.25 + i * 0.1);
                            float dir = i == 0 ? 1f : (i == 1 ? -1f : 0f);
                            c.arc(SH_SLASH, hp, 1.8f, 2.9f, 13, dir * 46f + (i == 2 ? 90f : 0f));
                            c.specialArc(hp, 1.6f, 2.6f, 13, -dir * 40f);
                            c.pt(ParticleTypes.SWEEP_ATTACK, hp, 6, 0.6);
                            c.dust(hp, 20, 1.0, 1.3f);
                            c.snd("entity.player.attack.sweep", 1.5f, 0.95f + i * 0.08f);
                            c.hitSector(c.yaw, 74, 6.0, 5.5f, false, 0.45, 0.1, st(StatusEffects.WITHER, 1.5));
                        }
                    }
                    if (t == 36) {
                        c.ringBurst(c.gOrigin(), 0.6f, 4.4f, 18, 22f);
                    }
                }));
        d.add(new SkillDef("修罗真身", 24, 74, 0, 24, true)
                .motion(mRise(6, 56, 1.0, 16f, -10f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:true_body", 1.5f, 0.8f);
                        c.snd("douluo:skill_shadow", 1.7f, 0.65f);
                    }
                    if (t == 12) {
                        c.ground(SH_CIRCLE, g, 2.2f, 12.4f, 58, 8f);
                        c.specialGround(g, 2.6f, 10.8f, 58, -14f);
                        c.orbitFx(SH_SPECIAL, g.add(0, 2.4, 0), 3.4, 0.3, 0.7f, 56, 0.0, 0.1, 4);
                        c.orbitFx(SH_ORB, g.add(0, 1.8, 0), 4.2, 0.2, 0.42f, 56, 0.4, -0.16, 6);
                        c.selfBuff(14.0, 1, StatusEffects.STRENGTH, StatusEffects.SPEED, StatusEffects.RESISTANCE);
                    }
                    if (t >= 16 && t < 52 && (t - 16) % 8 == 0) {
                        int i = (t - 16) / 8;
                        double a = i * 1.1;
                        Vec3d pp = groundAt(c.w, c.target.getPos().add(Math.cos(a) * 1.6, 0, Math.sin(a) * 1.6));
                        c.at(6, () -> {
                            c.beamFx(pp.add(0, 9.0, 0), pp.add(0, 0.2, 0), 0.55f, 11);
                            c.arc(SH_SPECIAL, pp.add(0, 1.3, 0), 1.4f, 2.2f, 12, 44f);
                            c.dust(pp.add(0, 1.0, 0), 18, 1.0, 1.2f);
                            c.hitCircle(pp, 2.2, 4.5f, true, 0.1, 0.1, st(StatusEffects.WITHER, 2.0));
                            c.sndAt(pp, "entity.lightning_bolt.impact", 1.3f, 0.8f);
                        });
                    }
                    if (t == 56) {
                        c.ground(SH_RING, g, 1.6f, 14.4f, 28, 28f);
                        c.ground(SH_RING, g, 1.2f, 10.0f, 24, -28f);
                        c.specialGround(g, 1.4f, 9.8f, 26, 0f);
                        c.arc(SH_SPECIAL, g.add(0, 2.0, 0), 2.6f, 6.2f, 18, 40f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, g.add(0, 1.4, 0), 3, 2.0);
                        c.pt(ParticleTypes.DAMAGE_INDICATOR, g.add(0, 1.4, 0), 40, 4.0);
                        c.dust(g.add(0, 1.8, 0), 80, 4.6, 2.2f);
                        c.snd("entity.generic.explode", 2.0f, 0.7f);
                        c.hitCircle(g, 9.6, 12f, true, 1.0, 0.35, st(StatusEffects.WITHER, 4.0, 0), st(StatusEffects.WEAKNESS, 4.0));
                    }
                }));
    }

    // ---- 12 唐三（蓝银蓝/紫）: 蓝银囚笼 / 八蛛矛 / 昊天之锤 / 紫极神光
    private static void buildTangSan() {
        BossDef d = def("tang_san", "唐三", 0.47, 0.95f, 1.0, Formatting.BLUE, 92, 140, 255, 5710, 1.05f);
        d.add(new SkillDef("蓝银囚笼", 9, 44, 0, 22, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 10f)) * (1f - smooth(clamp01((t - 30) / 12f)));
                    o.pitch = 10f * env;
                    o.up = c.S(0.1) * env;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.telegraph(tg, 3.2, 20);
                        c.snd("douluo:skill_nature", 1.3f, 1.0f);
                    }
                    if (t == 18) {
                        c.ground(SH_CIRCLE, tg, 1.4f, 6.6f, 44, 6f);
                        c.ground(SH_SPECIAL, tg, 1.2f, 4.6f, 44, -10f);
                        for (int i = 0; i < 6; i++) {
                            double a = i * Math.PI / 3;
                            Vec3d pp = tg.add(Math.cos(a) * 2.4, 0, Math.sin(a) * 2.4);
                            c.pillarFx(pp, 1.0f, 3.6f, 40);
                            c.spikeFx(pp, (float) Math.toDegrees(a), 0.7f, 1.8f, 38);
                        }
                        c.pt(ParticleTypes.HAPPY_VILLAGER, tg.add(0, 1.2, 0), 34, 2.2);
                        c.dust(tg.add(0, 1.2, 0), 40, 2.2, 1.6f);
                        c.snd("block.vine.break", 1.1f, 1.3f);
                        c.hitCircle(tg, 3.6, 6f, true, 0, 0.02, st(StatusEffects.SLOWNESS, 4.0, 2));
                    }
                    if (t == 38) {
                        c.ground(SH_RING, tg, 0.8f, 5.2f, 18, 20f);
                        c.pt(ParticleTypes.HAPPY_VILLAGER, tg.add(0, 1.0, 0), 24, 1.8);
                        c.sndAt(tg, "block.vine.break", 1.0f, 0.8f);
                        c.hitCircle(tg, 3.4, 3.5f, true, 0, 0.02, st(StatusEffects.SLOWNESS, 2.0, 1));
                    }
                }));
        d.add(new SkillDef("八蛛矛", 12, 44, 0, 14, false)
                .motion(mSlam(14, 20, 0.55, 0.25, -12f, 16f))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.telegraph(g, 5.2, 20);
                        c.snd("douluo:skill_poison", 1.4f, 1.1f);
                    }
                    if (t == 20) {
                        c.ground(SH_CIRCLE, g, 1.6f, 9.6f, 28, 8f);
                        c.ground(SH_RING, g, 1.2f, 10.4f, 24, 22f);
                        c.specialGround(g, 1.4f, 7.8f, 28, 14f);
                        for (int i = 0; i < 8; i++) {
                            double a = i * Math.PI / 4 + 0.2;
                            Vec3d pp = g.add(Math.cos(a) * 3.0, 0, Math.sin(a) * 3.0);
                            c.spikeFx(pp, (float) Math.toDegrees(a), 0.85f, 2.8f + (i % 2) * 0.5f, 22);
                            c.arc(SH_SLASH, g.add(Math.cos(a) * 2.6, 2.0, Math.sin(a) * 2.6), 1.4f, 2.2f, 14, 40f);
                        }
                        c.pt(ParticleTypes.ITEM_SLIME, g.add(0, 1.0, 0), 30, 2.6);
                        c.pt(ParticleTypes.CRIT, g.add(0, 1.0, 0), 30, 2.6);
                        c.dust(g.add(0, 1.2, 0), 44, 2.8, 1.6f);
                        c.snd("entity.spider.attack", 1.6f, 0.8f);
                        c.snd("entity.player.attack.strong", 1.5f, 1.2f);
                        c.hitCircle(g, 5.8, 9.5f, false, 0.9, 0.35, st(StatusEffects.POISON, 4.0, 1), st(StatusEffects.SLOWNESS, 2.0));
                    }
                }));
        d.add(new SkillDef("乱披风·昊天之锤", 10, 42, 0, 24, false)
                .motion(mThrust(10, 16, 0.5, 10f))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_metal", 1.3f, 1.1f);
                    }
                    if (t == 12) {
                        Vec3d from = c.point(c.S(0.5), 0, 1.3);
                        Vec3d tg = c.target.getPos().add(0, c.target.getHeight() * 0.45, 0);
                        int fly = 11;
                        Vec3d vel = tg.subtract(from).multiply(1.0 / fly);
                        c.specialArc(from, 1.8f, 2.6f, 24, 60f);
                        for (int i = 0; i < fly; i++) {
                            Vec3d pp = from.add(vel.multiply(i));
                            c.at(i, () -> {
                                c.orbitFx(SH_SPECIAL, pp, 0.35, 0.0, 0.55f, 4, 0.0, 0.3, 1);
                                c.dust(pp, 4, 0.3, 1.1f);
                            });
                        }
                        final Vec3d hp = tg;
                        c.at(fly, () -> {
                            Vec3d gp = groundAt(c.w, hp);
                            c.specialArc(hp, 2.2f, 3.4f, 14, 40f);
                            c.arc(SH_SLASH, hp, 1.8f, 2.8f, 13, -36f);
                            c.ground(SH_RING, gp, 0.6f, 4.6f, 20, 22f);
                            c.pt(ParticleTypes.CRIT, hp, 24, 1.6);
                            c.dust(hp, 26, 1.6, 1.5f);
                            c.sndAt(hp, "entity.player.attack.strong", 1.6f, 1.0f);
                            c.sndAt(hp, "item.shield.block", 1.1f, 1.0f);
                            c.hitCircle(gp, 3.3, 10f, false, 0.9, 0.45, st(StatusEffects.SLOWNESS, 2.0));
                        });
                    }
                }));
        d.add(new SkillDef("紫极神光", 14, 42, 0, 24, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 12f)) * (1f - smooth(clamp01((t - 28) / 12f)));
                    o.pitch = -6f * env;
                    o.fwd = -c.S(0.15) * env;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d eye = c.eye().add(0, 0.25, 0);
                    if (t == 0) {
                        c.snd("douluo:skill_lightning", 1.4f, 1.2f);
                    }
                    if (t >= 4 && t < 14 && t % 2 == 0) {
                        c.specialArc(eye, 0.35f + (t - 4) * 0.05f, 0.6f + (t - 4) * 0.07f, 8, 20f);
                        c.dust(eye, 8, 0.3, 1.0f);
                        c.pt(ParticleTypes.ENCHANT, eye, 6, 0.3);
                    }
                    if (t == 16) {
                        Vec3d tg = c.target.getPos().add(0, c.target.getHeight() * 0.6, 0);
                        Vec3d dir = tg.subtract(eye).normalize();
                        Vec3d end = eye.add(dir.multiply(17.0));
                        c.beamFx(eye, end, 0.9f, 13);
                        c.beamFx(eye, end, 0.4f, 11);
                        c.arc(SH_SPECIAL, tg, 1.5f, 2.6f, 14, 40f);
                        for (int i = 0; i < 4; i++) {
                            Vec3d pp = eye.add(dir.multiply(3.0 + i * 3.2));
                            c.at(i * 2, () -> {
                                c.arc(SH_SPECIAL, pp, 0.9f, 1.6f, 10, 60f);
                                c.dust(pp, 12, 0.5, 1.1f);
                            });
                        }
                        c.pt(ParticleTypes.END_ROD, tg, 26, 1.4);
                        c.snd("entity.evoker.cast_spell", 1.4f, 1.4f);
                        c.snd("entity.lightning_bolt.impact", 1.4f, 1.35f);
                        c.hitLine(eye, end, 2.4, 11f, true, 0.2, 0.0, st(StatusEffects.BLINDNESS, 3.0));
                    }
                }));
    }

    // ---- 13 比比东（紫金 · 死亡蛛皇 / 教皇）: 死亡蛛网 / 蛛皇毒刃 / 空间撕裂 / 死亡蛛皇·真身 / 教皇审判
    private static void buildBiDong() {
        BossDef d = def("bi_dong", "比比东", 0.57, 1.15f, 1.0, Formatting.DARK_PURPLE, 170, 84, 232, 5720, 0.85f);
        d.add(new SkillDef("死亡蛛网", 9, 44, 0, 24, false)
                .motion((c, t) -> {
                    Pose o = new Pose();
                    float env = smooth(clamp01(t / 10f)) * (1f - smooth(clamp01((t - 30) / 12f)));
                    o.pitch = 8f * env;
                    o.up = c.S(0.12) * env;
                    return o;
                })
                .effect((c, t) -> {
                    Vec3d tg = groundAt(c.w, c.target.getPos());
                    if (t == 0) {
                        c.telegraph(tg, 3.4, 16);
                        c.snd("douluo:skill_poison", 1.4f, 0.9f);
                    }
                    if (t == 16) {
                        c.ground(SH_CIRCLE, tg, 1.6f, 7.0f, 34, 6f);
                        c.specialGround(tg, 1.6f, 6.6f, 34, -10f);
                        c.ground(SH_RING, tg, 0.8f, 7.2f, 20, 22f);
                        Vec3d a = c.point(c.S(0.4), 0, 1.2);
                        for (int i = -2; i <= 2; i++) {
                            Vec3d pp = tg.add(c.fwd.multiply(-0.5)).add(c.right.multiply(i * 1.15));
                            double dlt = pp.distanceTo(a);
                            c.beamFx(a, pp.add(0, 0.25, 0), (float) Math.max(0.25, 0.52 - dlt * 0.02), 12);
                        }
                        c.pt(ParticleTypes.ITEM_SLIME, tg.add(0, 1.0, 0), 30, 2.4);
                        c.dust(tg.add(0, 1.0, 0), 34, 2.4, 1.5f);
                        c.snd("entity.spider.step", 1.4f, 0.8f);
                        c.hitCircle(tg, 3.4, 6f, true, 0, 0.03, st(StatusEffects.SLOWNESS, 4.0, 2), st(StatusEffects.POISON, 4.0, 0));
                    }
                }));
        d.add(new SkillDef("蛛皇毒刃", 7, 38, 0, 15, false)
                .motion(mDash(8, 12, 22, 0.75, 8f, 10f))
                .effect((c, t) -> {
                    if (t == 0) {
                        c.snd("douluo:skill_poison", 1.3f, 1.1f);
                    }
                    int[] hs = {12, 20};
                    for (int i = 0; i < hs.length; i++) {
                        if (t == hs[i]) {
                            float side = i == 0 ? 1f : -1f;
                            Vec3d hp = c.point(c.S(0.5), side * 0.2, 1.25);
                            c.arc(SH_SLASH, hp, 1.8f, 2.8f, 13, side * 48f);
                            c.specialArc(hp, 1.7f, 2.7f, 13, -side * 42f);
                            c.pt(ParticleTypes.ITEM_SLIME, hp, 14, 0.7);
                            c.dust(hp, 16, 0.8, 1.3f);
                            c.snd("entity.spider.attack", 1.4f, 1.05f + i * 0.1f);
                            c.hitSector(c.yaw, 72, 5.8, 6.5f, false, 0.45, 0.1, st(StatusEffects.POISON, 2.5, 1));
                        }
                    }
                    if (t == 26) {
                        c.ringBurst(c.gOrigin(), 0.5f, 3.4f, 16, 20f);
                    }
                }));
        d.add(new SkillDef("空间撕裂", 13, 54, 0, 22, false)
                .motion(mSpin(1f, 0.35, 5f, 10))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_shadow", 1.5f, 0.85f);
                    }
                    if (t == 8) {
                        c.ground(SH_CIRCLE, g, 2.0f, 9.6f, 44, 8f);
                    }
                    int[] tears = {14, 22, 30};
                    for (int i = 0; i < tears.length; i++) {
                        if (t == tears[i]) {
                            double a = Math.toRadians(c.yaw + i * 120);
                            Vec3d pp = g.add(Math.cos(a) * 4.6, 0, -Math.sin(a) * 4.6);
                            c.telegraph(pp, 2.4, 12);
                            c.at(4, () -> {
                                c.beamFx(pp.add(0, 8.5, 0), pp.add(0, 0.15, 0), 1.3f, 14);
                                c.arc(SH_SPECIAL, pp.add(0, 1.5, 0), 1.8f, 3.0f, 14, 50f);
                                c.arc(SH_SLASH, pp.add(0, 1.5, 0), 1.6f, 2.6f, 13, -44f);
                                c.specialGround(pp, 0.8f, 3.6f, 20, 30f);
                                c.pt(ParticleTypes.PORTAL, pp.add(0, 1.2, 0), 34, 1.4);
                                c.dust(pp.add(0, 1.2, 0), 26, 1.2, 1.4f);
                                c.sndAt(pp, "entity.enderman.teleport", 1.3f, 0.7f);
                                c.sndAt(pp, "douluo:skill_shadow", 1.2f, 1.2f);
                                c.hitCircle(pp, 2.8, 7.5f, true, 0.2, 0.25, st(StatusEffects.NAUSEA, 3.0), st(StatusEffects.WEAKNESS, 3.0));
                            });
                        }
                    }
                }));
        d.add(new SkillDef("死亡蛛皇·真身", 24, 76, 0, 24, true)
                .motion(mRise(6, 58, 1.1, 18f, -10f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:true_body", 1.5f, 0.75f);
                        c.snd("douluo:skill_poison", 1.6f, 0.7f);
                    }
                    if (t == 12) {
                        c.ground(SH_CIRCLE, g, 2.4f, 13.0f, 60, 8f);
                        c.specialGround(g, 2.6f, 12.4f, 60, -8f);
                        c.orbitFx(SH_SPECIAL, g.add(0, 2.4, 0), 3.6, 0.3, 0.62f, 58, 0.0, 0.09, 4);
                        c.orbitFx(SH_ORB, g.add(0, 1.8, 0), 4.0, 0.2, 0.42f, 58, 0.4, -0.15, 6);
                        c.selfBuff(14.0, 1, StatusEffects.STRENGTH, StatusEffects.SPEED, StatusEffects.RESISTANCE);
                        // v18：去掉“背后放射的 6 道紫色光束”（曾被误认成紫色翅膀/教皇），改为贴地扩散的蛛皇领域
                        for (int i = 0; i < 6; i++) {
                            double a = Math.toRadians(c.yaw + 60 + i * 48);
                            Vec3d pp = g.add(Math.cos(a) * 5.4, 0, -Math.sin(a) * 5.4);
                            c.specialGround(pp, 0.75f, 3.4f, 23, 24f + i * 20f);
                            c.spikeFx(pp, (float) Math.toDegrees(a), 0.82f, 2.2f, 38);
                            c.dust(pp.add(0, 0.6, 0), 18, 1.4, 1.6f);
                        }
                    }
                    if (t == 30) {
                        c.ground(SH_RING, g, 1.8f, 11.6f, 26, 24f);
                        c.ground(SH_RING, g, 1.2f, 8.4f, 22, -24f);
                        c.arc(SH_SPECIAL, g.add(0, 1.8, 0), 2.4f, 5.4f, 18, 36f);
                        c.pt(ParticleTypes.ITEM_SLIME, g.add(0, 1.4, 0), 40, 3.6);
                        c.pt(ParticleTypes.PORTAL, g.add(0, 1.4, 0), 30, 3.0);
                        c.dust(g.add(0, 1.8, 0), 60, 3.8, 1.9f);
                        c.snd("entity.spider.attack", 1.8f, 0.7f);
                        c.snd("entity.generic.explode", 1.4f, 1.0f);
                        c.hitCircle(g, 8.6, 9f, true, 0.9, 0.3, st(StatusEffects.POISON, 5.0, 1), st(StatusEffects.SLOWNESS, 3.0, 1));
                    }
                    if (t == 48) {
                        c.ground(SH_RING, g, 1.4f, 13.0f, 24, -26f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, g.add(0, 1.4, 0), 2, 1.8);
                        c.pt(ParticleTypes.PORTAL, g.add(0, 1.4, 0), 36, 3.4);
                        c.snd("entity.generic.explode", 1.5f, 0.9f);
                        c.hitCircle(g, 9.8, 8f, true, 0.8, 0.35, st(StatusEffects.POISON, 4.0, 1));
                    }
                }));
        // 第五魂技（教皇审判）：紫金圣裁光柱（v18：柱体缩小，不再生成 9 格高的巨大紫柱）
        d.add(new SkillDef("教皇审判", 18, 62, 0, 26, false)
                .motion(mRise(6, 48, 1.6, 0f, -12f, 12))
                .effect((c, t) -> {
                    Vec3d g = c.gOrigin();
                    if (t == 0) {
                        c.snd("douluo:skill_holy", 1.6f, 0.9f);
                        c.ringBurst(g, 0.8f, 4.4f, 20, 16f);
                    }
                    if (t >= 12 && t < 48 && (t - 12) % 9 == 0) {
                        int i = (t - 12) / 9;
                        Vec3d p = groundAt(c.w, c.target.getPos().add((i % 2 == 0 ? 1.4 : -1.2), 0, ((i % 3) - 1) * 1.3));
                        c.telegraph(p, 2.2, 18);
                        c.at(12, () -> {
                            c.pillarFx(p, 1.45f, 6.5f, 14);
                            c.ground(SH_RING, p, 0.6f, 3.4f, 16, 22f);
                            c.pt(ParticleTypes.END_ROD, p.add(0, 1.2, 0), 26, 1.2);
                            c.dust(p.add(0, 1.4, 0), 28, 1.4, 1.5f);
                            c.sndAt(p, "block.beacon.activate", 1.2f, 1.3f);
                            c.hitCircle(p, 2.4, 6.5f, true, 0.2, 0.15, st(StatusEffects.WEAKNESS, 3.0));
                        });
                    }
                    if (t == 48) {
                        c.ground(SH_RING, g, 1.4f, 10.0f, 22, 24f);
                        c.pt(ParticleTypes.EXPLOSION_EMITTER, g.add(0, 1.6, 0), 2, 1.6);
                        c.snd("entity.generic.explode", 1.4f, 1.05f);
                        c.hitCircle(g, 6.6, 8f, true, 0.6, 0.3, st(StatusEffects.SLOWNESS, 3.0, 1));
                    }
                }));
    }
}
