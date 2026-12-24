package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.minecraft.entity.EntityPose;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.network.packet.s2c.play.SubtitleS2CPacket;
import net.minecraft.network.packet.s2c.play.TitleFadeS2CPacket;
import net.minecraft.network.packet.s2c.play.TitleS2CPacket;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * v1.3.4 魂环沉浸式吸收：
 * - 右键背包魂环（CMD 2101..2105）不再瞬间吸收，改为盘膝入定；
 * - 时长：十年 5s / 百年 10s / 千年 20s / 万年 30s / 十万年 40s / 百万年 45s / 神赐魂环 50s；
 * - 吸收期间锁定移动/跳跃/攻击/交互并盘膝而坐，被吸收的魂环在头顶旋转并逐渐下降融入；
 * - P2 风险模式：期间仍会被攻击，受击即中断、进度清零、魂环不消耗（神赐魂环 5 秒后自动重新入定）；
 * - 完成后触发光柱/冲击波/环绕粒子/标题/音效，成功才真正扣除背包魂环并写入数据包魂环位。
 */
public final class SoulRingAbsorbManager {
    private static final class Absorb {
        UUID uuid;
        ServerPlayerEntity player;
        ServerWorld world;
        double x, y, z;
        long startMs;
        int durationMs;
        int cmd;
        int year;
        int sp;
        int tier;          // 1..5 普通，6 神赐
        boolean god;
        DisplayEntity.ItemDisplayEntity display;
        long nextChimeMs;
        int lastRemainTicks = -1;
    }

    private static final class FinishFx {
        DisplayEntity.ItemDisplayEntity display;
        ServerWorld world;
        double x, y, z;
        int tier;
        long startMs;
        int durationMs;
    }

    private static final Map<UUID, Absorb> ACTIVE = new ConcurrentHashMap<>();
    private static final Map<UUID, Long> GOD_RETRY_AT = new ConcurrentHashMap<>();
    private static final Map<UUID, Long> START_AT = new ConcurrentHashMap<>();
    private static final List<FinishFx> FINISH = new ArrayList<>();

    private SoulRingAbsorbManager() {
    }

    public static boolean isAbsorbing(ServerPlayerEntity p) {
        return p != null && ACTIVE.containsKey(p.getUuid());
    }

    public static boolean isAbsorbingTagged(ServerPlayerEntity p) {
        return p != null && (ACTIVE.containsKey(p.getUuid()) || p.getCommandTags().contains("dl_absorbing"));
    }

    /** 右键背包中的魂环物品：开始入定吸收。 */
    public static boolean tryStart(ServerPlayerEntity p, ItemStack held) {
        if (p == null || held == null || held.isEmpty()) return false;
        try {
            int cmd = CustomItems.cmdOf(held);
            if (cmd < 2101 || cmd > 2106) return false;
            if (ACTIVE.containsKey(p.getUuid()) || p.getCommandTags().contains("dl_absorbing")) {
                actionbar(p, "§e你正在吸收魂环，请先完成或等待被打断。");
                return true;
            }
            if (p.getCommandTags().contains("dl_in_dialog")) {
                actionbar(p, "§e请先关闭对话界面再吸收魂环。");
                return true;
            }
            long now = System.currentTimeMillis();
            Long last = START_AT.get(p.getUuid());
            if (last != null && now - last < 400L) {
                return true;
            }
            MinecraftServer server = p.getServer();
            if (server == null) return false;
            Scoreboard sb = server.getScoreboard();
            int awakened = GrowthManager.readScore(sb, p, "dl_awakened");
            if (awakened < 1) {
                actionbar(p, "§c你尚未觉醒武魂，无法吸收魂环。");
                return true;
            }
            int rings = GrowthManager.readScore(sb, p, "dl_rings");
            if (rings >= 9) {
                actionbar(p, "§e你已九环圆满，无法再吸收更多常规魂环（第十魂环需完成神位考验）。");
                return true;
            }
            NbtCompound nbt = held.getNbt();
            int year = 0;
            int sp = 0;
            if (nbt != null) {
                if (nbt.contains("dl_year")) year = nbt.getInt("dl_year");
                if (nbt.contains("dl_sp")) sp = nbt.getInt("dl_sp");
            }
            int cmdTier = MathHelper.clamp(cmd - 2100, 1, 5);
            int tier = year > 0 ? MathHelper.clamp(RingMeta.tierOfYear(year), 1, 5) : cmdTier;
            int power = GrowthManager.readScore(sb, p, "dl_power");
            int next = rings + 1;
            int need = next * 10;
            if (power < need) {
                actionbar(p, "§c魂力不足！吸收第" + next + "魂环需要魂力 " + need + "（当前 " + power + "）");
                return true;
            }
            if (next <= 3 && year >= 10000) {
                actionbar(p, "§c越级吸收失败！第1~3魂环位最多承受 9999 年，这枚魂环高达 " + RingMeta.fmtYear(year) + " 年。");
                return true;
            }
            if (next >= 4 && next <= 6 && year >= 100000) {
                actionbar(p, "§c越级吸收失败！第4~6魂环位最多承受 99999 年，这枚魂环高达 " + RingMeta.fmtYear(year) + " 年。");
                return true;
            }
            int duration = durationMsFor(year, cmdTier);
            START_AT.put(p.getUuid(), now);
            begin(p, cmd, year, sp, tier, duration, false);
            return true;
        } catch (Throwable ignored) {
            return false;
        }
    }

    /** 神赐魂环（第十魂环）：由 god/finalize 打上 dl_god_ring_pending 后自动开始 50 秒吸收。 */
    private static void startGod(ServerPlayerEntity p) {
        try {
            if (p == null || ACTIVE.containsKey(p.getUuid())) return;
            begin(p, 0, 0, 0, 6, 50_000, true);
        } catch (Throwable ignored) {
        }
    }

    private static void begin(ServerPlayerEntity p, int cmd, int year, int sp, int tier, int durationMs, boolean god) {
        Absorb a = new Absorb();
        a.uuid = p.getUuid();
        a.player = p;
        a.world = p.getServerWorld();
        a.x = p.getX();
        a.y = p.getY();
        a.z = p.getZ();
        a.startMs = System.currentTimeMillis();
        a.durationMs = durationMs;
        a.cmd = cmd;
        a.year = year;
        a.sp = sp;
        a.tier = tier;
        a.god = god;
        a.nextChimeMs = a.startMs + Math.max(2500L, durationMs / 3L);
        ACTIVE.put(a.uuid, a);
        p.addCommandTag("dl_absorbing");
        p.setPose(EntityPose.SITTING);
        p.setVelocity(0, 0, 0);
        p.velocityModified = true;
        spawnAbsorbDisplay(a);
        playSoundAt(a.world, a.x, a.y + 1.0, a.z, "douluo:ring_absorb", "master", 1.0f, god ? 0.85f : 0.95f);
        try {
            a.world.playSound(null, a.x, a.y + 1.0, a.z, SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,
                    SoundCategory.PLAYERS, 0.7f, 0.8f + tier * 0.08f);
        } catch (Throwable ignored) {
        }
        if (god) {
            actionbar(p, "§6神赐魂环正在头顶凝聚……盘膝入定 50 秒（受击会中断并重来）");
            sendTitle(p, Text.literal("神赐魂环 · 入定承接").formatted(Formatting.GOLD, Formatting.BOLD),
                    Text.literal("50 秒内不可移动 · 受击将中断").formatted(Formatting.YELLOW));
        } else {
            String tn = RingMeta.TIER_NAMES[MathHelper.clamp(tier, 1, 5)];
            int sec = durationMs / 1000;
            actionbar(p, "§b开始吸收" + tn + "魂环……盘膝入定 " + sec + " 秒（受击会打断，魂环不消耗）");
            sendTitle(p, Text.literal("盘膝入定 · 吸收" + tn + "魂环").formatted(Formatting.AQUA, Formatting.BOLD),
                    Text.literal("时长 " + sec + " 秒 · 受击将中断").formatted(Formatting.GRAY));
        }
        sendSync(a, durationMs / 50);
    }

    private static void spawnAbsorbDisplay(Absorb a) {
        try {
            DisplayEntity.ItemDisplayEntity d = new DisplayEntity.ItemDisplayEntity(EntityType.ITEM_DISPLAY, a.world);
            d.setPosition(a.x, a.y + 2.6, a.z);
            d.setNoGravity(true);
            d.setInvulnerable(true);
            d.addCommandTag("dl_absorb_ring");
            ItemStack stack = new ItemStack(Items.AMETHYST_SHARD);
            stack.getOrCreateNbt().putInt("CustomModelData", 4800 + MathHelper.clamp(a.tier, 1, 6));
            d.getStackReference(0).set(stack);
            SkillFxManager.applyDisplayEx(d, a.x, a.y + 2.6, a.z, 1.7f, 1.7f, 1.7f, 0f, 0f, false, 28.0f);
            if (a.world.spawnEntity(d)) {
                a.display = d;
            } else {
                d.discard();
            }
        } catch (Throwable ignored) {
        }
    }

    public static void tick(MinecraftServer server) {
        if (server == null) return;
        long now = System.currentTimeMillis();
        // 完成后的扩散特效
        tickFinish(now);

        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            try {
                Absorb a = ACTIVE.get(p.getUuid());
                if (a != null) {
                    tickAbsorb(server, p, a, now);
                    continue;
                }
                if (p.getCommandTags().contains("dl_god_ring_pending")) {
                    int ring = GrowthManager.readScore(server.getScoreboard(), p, "dl_god_ring");
                    if (ring >= 1) {
                        p.getCommandTags().remove("dl_god_ring_pending");
                        GOD_RETRY_AT.remove(p.getUuid());
                        continue;
                    }
                    if (p.getCommandTags().contains("dl_in_dialog")) continue;
                    Long retry = GOD_RETRY_AT.get(p.getUuid());
                    if (retry == null || now >= retry) {
                        startGod(p);
                    }
                }
            } catch (Throwable ignored) {
            }
        }
        // 离线/切维度清理
        for (Iterator<Map.Entry<UUID, Absorb>> it = ACTIVE.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, Absorb> en = it.next();
            Absorb a = en.getValue();
            if (server.getPlayerManager().getPlayer(en.getKey()) == null) {
                discardDisplay(a);
                it.remove();
            }
        }
    }

    private static void tickAbsorb(MinecraftServer server, ServerPlayerEntity p, Absorb a, long now) {
        if (!p.isAlive() || p.isDead()) {
            cancelInternal(p, a, false);
            return;
        }
        if (p.getWorld() != a.world) {
            cancelInternal(p, a, false);
            return;
        }
        // 盘膝坐姿 + 锁定移动（服务端拉回锚点 + 状态效果）
        p.setPose(EntityPose.SITTING);
        p.setVelocity(0, Math.min(0, p.getVelocity().y), 0);
        p.velocityModified = true;
        if (p.squaredDistanceTo(a.x, a.y, a.z) > 0.035) {
            p.requestTeleport(a.x, a.y, a.z);
        }
        p.fallDistance = 0;
        if (server.getTicks() % 5 == 0) {
            p.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 14, 255, false, false, false));
            p.addStatusEffect(new StatusEffectInstance(StatusEffects.JUMP_BOOST, 14, 128, false, false, false));
            p.addStatusEffect(new StatusEffectInstance(StatusEffects.MINING_FATIGUE, 14, 255, false, false, false));
        }

        long elapsed = now - a.startMs;
        if (elapsed >= a.durationMs) {
            finish(p, a, now);
            return;
        }
        int remainTicks = Math.max(1, (int) ((a.durationMs - elapsed + 49L) / 50L));
        int totalTicks = Math.max(1, a.durationMs / 50);
        if (remainTicks != a.lastRemainTicks) {
            a.lastRemainTicks = remainTicks;
            sendSync(a, remainTicks);
        }

        double prog = MathHelper.clamp(elapsed / (double) a.durationMs, 0.0, 1.0);
        // 前 65% 悬浮头顶旋转，后 35% 逐渐下降融入体内
        double drop = prog > 0.65 ? (prog - 0.65) / 0.35 : 0.0;
        double headY = p.getY() + p.getHeight() + 0.72;
        double ringY = headY - drop * 1.02;
        float grow = 1.55f + 0.35f * (float) prog;
        float yaw = (elapsed * 0.17f) % 360.0f;
        double bob = 0.045 * Math.sin(elapsed * 0.004);
        if (a.display == null || a.display.isRemoved()) {
            spawnAbsorbDisplay(a);
        }
        if (a.display != null && !a.display.isRemoved()) {
            SkillFxManager.applyDisplayEx(a.display, p.getX(), ringY + bob, p.getZ(),
                    grow, grow, grow, yaw, 0f, false, 28.0f);
        }

        // 环绕粒子（每 2 tick 少量，避免卡顿）
        if (server.getTicks() % 2 == 0) {
            try {
                DustParticleEffect dust = new DustParticleEffect(tierVec(a.tier), 1.0f);
                double ang = elapsed * 0.006;
                for (int i = 0; i < 3; i++) {
                    double a2 = ang + i * (Math.PI * 2.0 / 3.0);
                    double r = 0.65 + 0.1 * Math.sin(elapsed * 0.003 + i);
                    a.world.spawnParticles(dust, p.getX() + Math.cos(a2) * r, ringY + 0.05 * Math.sin(elapsed * 0.01 + i),
                            p.getZ() + Math.sin(a2) * r, 1, 0.0, 0.0, 0.0, 0.0);
                }
                if (server.getTicks() % 10 == 0) {
                    a.world.spawnParticles(ParticleTypes.END_ROD, p.getX(), ringY, p.getZ(), 2, 0.45, 0.05, 0.45, 0.01);
                }
            } catch (Throwable ignored) {
            }
        }
        if (now >= a.nextChimeMs && elapsed < a.durationMs - 1500L) {
            a.nextChimeMs = now + Math.max(3000L, a.durationMs / 3L);
            playSoundAt(a.world, p.getX(), p.getY() + 1.0, p.getZ(), "douluo:ring_absorb", "master",
                    0.55f, a.god ? 1.0f : 1.05f);
        }
    }

    private static void finish(ServerPlayerEntity p, Absorb a, long now) {
        ACTIVE.remove(a.uuid);
        p.getCommandTags().remove("dl_absorbing");
        p.setPose(EntityPose.STANDING);
        p.setVelocity(0, 0, 0);
        sendSyncZero(p);
        try {
            if (a.god) {
                p.getCommandTags().remove("dl_god_ring_pending");
                GOD_RETRY_AT.remove(p.getUuid());
                runCmd(p.getServer(), "scoreboard players set " + p.getName().getString() + " dl_god_ring 1");
                runCmd(p.getServer(), "scoreboard players set " + p.getName().getString() + " dl_god_skill 1");
                runCmd(p.getServer(), "scoreboard players set " + p.getName().getString() + " dl_ring10 6");
                runCmd(p.getServer(), "execute as " + p.getName().getString() + " run function douluo:gameplay/god/ring_done");
            } else {
                if (!removeOneRing(p, a.cmd, a.year, a.sp)) {
                    discardDisplay(a);
                    actionbar(p, "§c魂环已不在背包中，吸收取消。");
                    return;
                }
                String name = p.getName().getString();
                runCmd(p.getServer(), "scoreboard players set #ring_yr dl_tmp " + a.year);
                runCmd(p.getServer(), "scoreboard players set #ring_sp dl_tmp " + a.sp);
                runCmd(p.getServer(), "scoreboard players set " + name + " dl_tmp_q " + MathHelper.clamp(a.cmd - 2100, 1, 5));
                runCmd(p.getServer(), "execute as " + name + " run function douluo:gameplay/ring/absorb_ok");
            }
        } catch (Throwable ignored) {
        }

        // 完成特效：魂环扩张升空 + 光柱 + 冲击波 + 环绕尘粒 + 音效 + 标题
        try {
            if (a.display != null && !a.display.isRemoved()) {
                FinishFx fx = new FinishFx();
                fx.display = a.display;
                fx.world = a.world;
                fx.x = p.getX();
                fx.y = p.getY();
                fx.z = p.getZ();
                fx.tier = a.tier;
                fx.startMs = now;
                fx.durationMs = 950;
                FINISH.add(fx);
            } else {
                discardDisplay(a);
            }
            spawnFinishParticles(a.world, p.getX(), p.getY(), p.getZ(), a.tier);
            playSoundAt(a.world, p.getX(), p.getY() + 1.0, p.getZ(), "douluo:ring_absorb", "master", 1.0f, 1.28f);
            a.world.playSound(null, p.getX(), p.getY() + 1.0, p.getZ(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE,
                    SoundCategory.PLAYERS, 0.85f, 1.0f);
            if (!a.god) {
                int tierName = MathHelper.clamp(a.tier, 1, 5);
                String ringName = RingMeta.TIER_NAMES[tierName] + "魂环"
                        + (a.sp > 0 ? "·" + RingMeta.speciesName(a.sp) : "")
                        + (a.year > 0 ? "（" + RingMeta.fmtYear(a.year) + "年）" : "");
                Formatting fc = switch (tierName) {
                    case 1 -> Formatting.WHITE;
                    case 2 -> Formatting.YELLOW;
                    case 3 -> Formatting.LIGHT_PURPLE;
                    case 4 -> Formatting.DARK_PURPLE;
                    default -> Formatting.RED;
                };
                sendTitle(p, Text.literal("吸收完成 · " + ringName).formatted(fc, Formatting.BOLD),
                        Text.literal("第" + (GrowthManager.readScore(p.getServer().getScoreboard(), p, "dl_rings"))
                                + "魂环已归位 · 魂技威力提升").formatted(Formatting.GOLD));
                actionbar(p, "§a✔ 吸收完成！" + ringName + " 已归位，魂环常驻脚底。");
            }
        } catch (Throwable ignored) {
        }
    }

    private static void tickFinish(long now) {
        for (Iterator<FinishFx> it = FINISH.iterator(); it.hasNext(); ) {
            FinishFx fx = it.next();
            if (fx.display == null || fx.display.isRemoved()) {
                it.remove();
                continue;
            }
            long elapsed = now - fx.startMs;
            if (elapsed >= fx.durationMs) {
                try {
                    fx.display.discard();
                } catch (Throwable ignored) {
                }
                it.remove();
                continue;
            }
            float t = MathHelper.clamp(elapsed / (float) fx.durationMs, 0.0f, 1.0f);
            float ease = 1.0f - (1.0f - t) * (1.0f - t);
            float scale = 2.25f + 3.3f * ease;
            double y = fx.y + 1.55 + 2.4 * ease;
            float yaw = (elapsed * 0.45f) % 360.0f;
            SkillFxManager.applyDisplayEx(fx.display, fx.x, y, fx.z, scale, scale, scale, yaw, 0f, false, 36.0f);
        }
    }

    private static void spawnFinishParticles(ServerWorld world, double x, double y, double z, int tier) {
        try {
            DustParticleEffect dust = new DustParticleEffect(tierVec(tier), 1.25f);
            // 三圈向外扩散的冲击波尘环
            double[] radii = {0.9, 1.8, 2.8};
            int[] counts = {14, 20, 28};
            for (int k = 0; k < radii.length; k++) {
                double r = radii[k];
                int cnt = counts[k];
                for (int i = 0; i < cnt; i++) {
                    double ang = Math.PI * 2.0 * i / cnt;
                    world.spawnParticles(dust, x + Math.cos(ang) * r, y + 0.25 + k * 0.22,
                            z + Math.sin(ang) * r, 1, 0.0, 0.02, 0.0, 0.0);
                }
            }
            // 垂直光柱
            for (int i = 0; i < 18; i++) {
                world.spawnParticles(ParticleTypes.END_ROD, x + (i % 2 == 0 ? 0.15 : -0.15), y + 0.3 + i * 0.32,
                        z + (i % 3 == 0 ? 0.15 : -0.12), 1, 0.05, 0.0, 0.05, 0.01);
            }
            world.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, x, y + 1.1, z, 1, 0.2, 0.3, 0.2, 0.35);
            world.spawnParticles(ParticleTypes.GLOW, x, y + 1.2, z, 24, 0.9, 1.0, 0.9, 0.12);
            world.spawnParticles(ParticleTypes.END_ROD, x, y + 1.0, z, 30, 1.3, 1.2, 1.3, 0.18);
        } catch (Throwable ignored) {
        }
    }

    private static Vector3f tierVec(int tier) {
        return switch (MathHelper.clamp(tier, 1, 6)) {
            case 1 -> new Vector3f(0.94f, 0.96f, 1.0f);
            case 2 -> new Vector3f(1.0f, 0.84f, 0.24f);
            case 3 -> new Vector3f(0.76f, 0.36f, 1.0f);
            case 4 -> new Vector3f(0.30f, 0.06f, 0.42f);
            case 5 -> new Vector3f(1.0f, 0.16f, 0.16f);
            default -> new Vector3f(1.0f, 0.80f, 0.22f);
        };
    }

    /** P2 风险模式：受击打断。 */
    public static void interrupt(ServerPlayerEntity p, String reason) {
        if (p == null) return;
        Absorb a = ACTIVE.get(p.getUuid());
        if (a == null) return;
        cancelInternal(p, a, true);
        actionbar(p, "§c✖ 魂环吸收被打断！进度清零，魂环未消耗" + (a.god ? "（5 秒后重新入定）" : "，可重新右键吸收"));
        sendTitle(p, Text.literal("吸收被打断").formatted(Formatting.RED, Formatting.BOLD),
                Text.literal(a.god ? "神赐魂环保留 · 5 秒后重新入定" : "魂环未消耗 · 可重新右键吸收").formatted(Formatting.GRAY));
        try {
            a.world.spawnParticles(ParticleTypes.SMOKE, p.getX(), p.getY() + 1.0, p.getZ(), 24, 0.7, 0.7, 0.7, 0.03);
            playSoundAt(a.world, p.getX(), p.getY() + 1.0, p.getZ(), "minecraft:block.beacon.deactivate", "master", 0.8f, 0.6f);
        } catch (Throwable ignored) {
        }
    }

    private static void cancelInternal(ServerPlayerEntity p, Absorb a, boolean wasInterrupt) {
        ACTIVE.remove(a.uuid);
        discardDisplay(a);
        try {
            p.getCommandTags().remove("dl_absorbing");
            if (p.getPose() == EntityPose.SITTING) {
                p.setPose(EntityPose.STANDING);
            }
            p.setVelocity(0, 0, 0);
        } catch (Throwable ignored) {
        }
        sendSyncZero(p);
        if (a.god) {
            // 神赐魂环不可丢失：保留 pending 标签，稍后自动重来
            GOD_RETRY_AT.put(a.uuid, System.currentTimeMillis() + 5000L);
        }
    }

    /** 离线/停服清理：不留实体与标签，神赐魂环 pending 保留以便下次进入自动重来。 */
    public static void onDisconnect(ServerPlayerEntity p) {
        if (p == null) return;
        try {
            Absorb a = ACTIVE.remove(p.getUuid());
            if (a != null) {
                discardDisplay(a);
                p.getCommandTags().remove("dl_absorbing");
                p.setPose(EntityPose.STANDING);
                sendSyncZero(p);
                if (a.god) GOD_RETRY_AT.put(p.getUuid(), System.currentTimeMillis() + 5000L);
            }
            START_AT.remove(p.getUuid());
        } catch (Throwable ignored) {
        }
    }

    public static void clearAll(MinecraftServer server) {
        try {
            if (server != null) {
                for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
                    Absorb a = ACTIVE.remove(p.getUuid());
                    if (a != null) {
                        discardDisplay(a);
                        p.getCommandTags().remove("dl_absorbing");
                        p.setPose(EntityPose.STANDING);
                        sendSyncZero(p);
                        if (a.god) GOD_RETRY_AT.put(p.getUuid(), System.currentTimeMillis() + 5000L);
                    }
                }
            }
            for (Absorb a : ACTIVE.values()) discardDisplay(a);
            ACTIVE.clear();
            for (FinishFx fx : FINISH) {
                if (fx.display != null && !fx.display.isRemoved()) fx.display.discard();
            }
            FINISH.clear();
            START_AT.clear();
        } catch (Throwable ignored) {
        }
    }

    private static void discardDisplay(Absorb a) {
        try {
            if (a.display != null && !a.display.isRemoved()) a.display.discard();
        } catch (Throwable ignored) {
        }
        a.display = null;
    }

    private static boolean removeOneRing(ServerPlayerEntity p, int cmd, int year, int sp) {
        try {
            for (int i = 0; i < p.getInventory().size(); i++) {
                ItemStack st = p.getInventory().getStack(i);
                if (st == null || st.isEmpty() || !st.isOf(Items.SNOWBALL)) continue;
                if (CustomItems.cmdOf(st) != cmd) continue;
                NbtCompound n = st.getNbt();
                int y = 0, s = 0;
                if (n != null) {
                    if (n.contains("dl_year")) y = n.getInt("dl_year");
                    if (n.contains("dl_sp")) s = n.getInt("dl_sp");
                }
                if (y != year || s != sp) continue;
                ItemStack removed = p.getInventory().removeStack(i, 1);
                if (removed == null || removed.isEmpty()) {
                    st.decrement(1);
                }
                p.getInventory().markDirty();
                return true;
            }
        } catch (Throwable ignored) {
        }
        return false;
    }

    private static int durationMsFor(int year, int tier) {
        int y = year > 0 ? year : RingMeta.defaultYearForTier(tier);
        if (y < 100) return 5_000;          // 十年 5s
        if (y < 1000) return 10_000;        // 百年 10s
        if (y < 10_000) return 20_000;      // 千年 20s
        if (y < 100_000) return 30_000;     // 万年 30s
        if (y < 1_000_000) return 40_000;   // 十万年 40s
        return 45_000;                      // 百万年 45s
    }

    private static void sendSync(Absorb a, int remainTicks) {
        try {
            sendSync(a.player, remainTicks, Math.max(1, a.durationMs / 50), a.tier, a.year, a.god);
        } catch (Throwable ignored) {
        }
    }

    private static void sendSyncZero(ServerPlayerEntity p) {
        try {
            sendSync(p, 0, 1, 0, 0, false);
        } catch (Throwable ignored) {
        }
    }

    private static void sendSync(ServerPlayerEntity p, int remain, int total, int tier, int year, boolean god) {
        if (p == null || !DouluoUiMod.hasUiClient(p)) return;
        try {
            PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
            buf.writeInt(remain);
            buf.writeInt(total);
            buf.writeInt(tier);
            buf.writeInt(year);
            buf.writeBoolean(god);
            ServerPlayNetworkingHolder.send(p, buf);
        } catch (Throwable ignored) {
        }
    }

    /** 独立内部类，避免主类直接依赖可能缺失的 fabric API 类导致类加载问题（本项目已带 fabric-networking-api-v1）。 */
    private static final class ServerPlayNetworkingHolder {
        static void send(ServerPlayerEntity p, PacketByteBuf buf) {
            net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking.send(p, DouluoUiMod.RING_ABSORB_CHANNEL, buf);
        }
    }

    private static void actionbar(ServerPlayerEntity p, String msg) {
        try {
            p.sendMessageToClient(Text.literal(msg), true);
        } catch (Throwable ignored) {
        }
    }

    private static void sendTitle(ServerPlayerEntity p, Text title, Text subtitle) {
        try {
            p.networkHandler.sendPacket(new TitleFadeS2CPacket(8, 42, 14));
            p.networkHandler.sendPacket(new SubtitleS2CPacket(subtitle));
            p.networkHandler.sendPacket(new TitleS2CPacket(title));
        } catch (Throwable ignored) {
        }
    }

    private static void runCmd(MinecraftServer server, String cmd) {
        if (server == null) return;
        try {
            server.getCommandManager().executeWithPrefix(server.getCommandSource().withSilent(), cmd);
        } catch (Throwable ignored) {
        }
    }

    private static void playSoundAt(ServerWorld world, double x, double y, double z, String soundId, String source,
                                    float volume, float pitch) {
        if (world == null) return;
        try {
            String cmd = String.format(java.util.Locale.ROOT,
                    "playsound %s %s @a %.2f %.2f %.2f %.2f %.2f", soundId, source, x, y, z, volume, pitch);
            world.getServer().getCommandManager().executeWithPrefix(
                    world.getServer().getCommandSource().withWorld(world).withSilent(), cmd);
        } catch (Throwable ignored) {
        }
    }
}