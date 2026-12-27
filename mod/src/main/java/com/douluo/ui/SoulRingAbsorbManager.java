package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.minecraft.entity.EntityPose;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import java.util.Iterator;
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
        int slot;
        Vec3d from;
        long nextChimeMs;
        int lastRemainTicks = -1;
    }

    private static final Map<UUID, Absorb> ACTIVE = new ConcurrentHashMap<>();
    private static final Map<UUID, Long> GOD_RETRY_AT = new ConcurrentHashMap<>();
    private static final Map<UUID, Long> START_AT = new ConcurrentHashMap<>();
    private SoulRingAbsorbManager() {
    }

    public static boolean isAbsorbing(ServerPlayerEntity p) {
        return p != null && ACTIVE.containsKey(p.getUuid());
    }

    public static boolean isAbsorbingTagged(ServerPlayerEntity p) {
        return p != null && (ACTIVE.containsKey(p.getUuid()) || p.getCommandTags().contains("dl_absorbing"));
    }

    // Existing duration and packet code uses milliseconds. Derive them from world age.
    private static long gameMs(ServerPlayerEntity player) {
        return player.getWorld().getTime() * 50L;
    }

    /** 右键背包中的魂环物品：开始入定吸收。 */
    public static boolean tryStart(ServerPlayerEntity p, ItemStack held) {
        return RingLead.useItem(p,held);
    }
    static boolean canDraw(ServerPlayerEntity p,int year){
        if(p==null || !p.isAlive() || p.isSpectator())return false;
        String why=refusal(p,year);
        if(why==null)return true;
        actionbar(p,why);return false;
    }
    private static String refusal(ServerPlayerEntity p,int year){
        if(isAbsorbingTagged(p))return "§e你正在吸收魂环。";
        if(p.getCommandTags().contains("dl_in_dialog") || BossBattle.inCut(p))return "§e请等当前演出结束再吸收。";
        if(p.hasVehicle() || p.isFallFlying() || p.isSleeping())return "§e请先落地并离开载具。";
        Long last=START_AT.get(p.getUuid());
        if(last!=null && gameMs(p)-last<400L)return "§e请稍候再牵引魂环。";
        if(CombatEvents.score(p,"dl_awakened")<1)return "§c你尚未觉醒武魂。";
        int rings=CombatEvents.score(p,"dl_rings");
        if(rings>=9)return "§e你已九环圆满。第十环需完成神位考验。";
        int next=rings+1,power=CombatEvents.score(p,"dl_power");
        if(power<next*10)return "§c第"+next+"魂环需要魂力 "+next*10+"（当前 "+power+"）";
        if(next<=3 && year>=10_000)return "§c前三环最多承受 9,999 年。";
        if(next<=6 && year>=100_000)return "§c第四至第六环最多承受 99,999 年。";
        return null;
    }
    static boolean drawFrom(ServerPlayerEntity p,ItemStack held,Vec3d origin){
        if(p==null || held==null || !held.isOf(Items.SNOWBALL))return false;
        int cmd=CustomItems.cmdOf(held);
        if(cmd<2101 || cmd>2106)return false;
        NbtCompound nbt=held.getNbt();
        int year=nbt==null?0:nbt.getInt("dl_year");
        int sp=nbt==null?0:nbt.getInt("dl_sp");
        if(year<0 || sp<0 || findRing(p,cmd,year,sp)<0)return false;
        int effectiveYear=year>0?year:RingMeta.defaultYearForTier(cmd-2100);
        if(!canDraw(p,effectiveYear))return true;
        int tier=MathHelper.clamp(year>0?RingMeta.tierOfYear(year):cmd-2100,1,5);
        START_AT.put(p.getUuid(),gameMs(p));
        begin(p,cmd,year,sp,tier,durationMsFor(year,tier),false,origin);
        return true;
    }

    /** 神赐魂环（第十魂环）：由 god/finalize 打上 dl_god_ring_pending 后自动开始 50 秒吸收。 */
    private static void startGod(ServerPlayerEntity p) {
        if (isAbsorbing(p) || !safeForGod(p)) return;
        Fighter f = CombatEvents.fighter(p);
        if (f.guarding() || f.dodging() || f.now() - Math.max(f.lastCast, f.lastBasic) < 30
                || !p.getWorld().getEntitiesByClass(net.minecraft.entity.mob.MobEntity.class,
                        p.getBoundingBox().expand(12, 7, 12), mob -> mob.isAlive() && mob.getTarget() == p).isEmpty()) {
            GOD_RETRY_AT.put(p.getUuid(), gameMs(p) + 1000L);
            return;
        }
        begin(p, 0, 0, 0, 6, 50_000, true, null);
    }

    private static boolean safeForGod(ServerPlayerEntity p) {
        return p.isAlive() && !p.isRemoved() && !p.isSpectator() && p.isOnGround()
                && !p.hasVehicle() && !p.isSleeping() && !p.isFallFlying() && !p.getAbilities().flying
                && !p.isTouchingWater() && !p.isInLava() && !p.isOnFire() && p.hurtTime <= 0
                && !p.getCommandTags().contains("dl_in_dialog") && !BossBattle.inCut(p) && !BossBattle.inArena(p)
                && p.getCommandTags().contains("dl_god_ring_pending") && CombatEvents.score(p,"dl_god_done")==1;
    }

    private static void begin(ServerPlayerEntity p, int cmd, int year, int sp, int tier, int durationMs, boolean god, Vec3d origin) {
        Absorb a = new Absorb();
        a.uuid = p.getUuid();
        a.player = p;
        a.world = p.getServerWorld();
        a.x = p.getX();
        a.y = p.getY();
        a.z = p.getZ();
        a.startMs = gameMs(p);
        a.durationMs = durationMs;
        a.cmd = cmd;
        a.year = year;
        a.sp = sp;
        a.tier = tier;
        a.god = god;
        a.from = origin;
        a.slot = god ? 10 : CombatEvents.score(p,"dl_rings")+1;
        a.nextChimeMs = a.startMs + Math.max(2500L, durationMs / 3L);
        RingLead.cancel(p,null);
        ACTIVE.put(a.uuid, a);
        p.addCommandTag("dl_absorbing");
        p.setPose(EntityPose.SITTING);
        p.setVelocity(0, 0, 0);
        p.velocityModified = true;
        CombatEvents.meditation(p, style(a), durationMs / 50, durationMs / 50, a.from,a.year,a.god);
        playSoundAt(a.world, a.x, a.y + 1.0, a.z, "douluo:ring_absorb", "master", 1.0f, god ? 0.85f : 0.95f);
        try {
            a.world.playSound(null, a.x, a.y + 1.0, a.z, SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,
                    SoundCategory.PLAYERS, 0.7f, 0.8f + tier * 0.08f);
        } catch (Throwable ignored) {
        }
        // One progress widget is enough. Do not cover the gathering ring with title packets.
        if(!net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking.canSend(p,DouluoUiMod.RING_ABSORB_CHANNEL))
            actionbar(p,"§b吸收中 · " + durationMs/1000 + " 秒，受击会中断。");
        sendSync(a, durationMs / 50);
    }

    private static int style(Absorb a) {
        return a.god ? 6 : a.year >= 1_000_000 ? (a.sp==20?11:7) : a.tier;
    }

    public static void tick(MinecraftServer server) {
        if (server == null) return;
        for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
            long now = gameMs(p);
            try {
                Absorb a = ACTIVE.get(p.getUuid());
                if (a != null && a.player != p) {
                    restorePlayer(p);
                    continue;
                }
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
        if (server.getTicks() % 200 == 0) {
            long cutoff = server.getOverworld().getTime() * 50L;
            GOD_RETRY_AT.values().removeIf(t -> t <= cutoff);
            START_AT.values().removeIf(t -> t + 400L <= cutoff);
        }
        // 离线/切维度清理
        for (Iterator<Map.Entry<UUID, Absorb>> it = ACTIVE.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, Absorb> en = it.next();
            if (server.getPlayerManager().getPlayer(en.getKey()) == null) {
                it.remove();
            }
        }
    }

    private static void tickAbsorb(MinecraftServer server, ServerPlayerEntity p, Absorb a, long now) {
        if (!p.isAlive() || p.isDead()) {
            cancelInternal(p, a, false);
            return;
        }
        if (p.getWorld() != a.world || p.isSpectator() || (a.god && !safeForGod(p))) {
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
            finish(p, a);
            return;
        }
        int remainTicks = Math.max(1, (int) ((a.durationMs - elapsed + 49L) / 50L));
        int totalTicks = Math.max(1, a.durationMs / 50);
        if (remainTicks != a.lastRemainTicks) {
            a.lastRemainTicks = remainTicks;
            sendSync(a, remainTicks);
        }

        if ((server.getTicks()+p.getId())%10 == 0) {
            CombatEvents.meditation(p,style(a),remainTicks,totalTicks,a.from,a.year,a.god);
        }
        if (now >= a.nextChimeMs && elapsed < a.durationMs - 1500L) {
            a.nextChimeMs = now + Math.max(3000L, a.durationMs / 3L);
            playSoundAt(a.world, p.getX(), p.getY() + 1.0, p.getZ(), "douluo:ring_absorb", "master",
                    0.55f, a.god ? 1.0f : 1.05f);
        }
    }

    private static void finish(ServerPlayerEntity p, Absorb a) {
        if (!ACTIVE.remove(a.uuid,a)) return;
        p.removeScoreboardTag("dl_absorbing");
        p.setPose(EntityPose.STANDING);
        p.setVelocity(0,0,0);
        sendSyncZero(p);
        var server=p.getServer();
        var source=p.getCommandSource().withLevel(2).withSilent();
        // Execute in this player's world, then check the actual slot. A missing data
        // pack or a moved item must not consume a ring or report a successful grant.
        if (a.god) {
            if (CombatEvents.score(p,"dl_god_ring")<1)
                server.getCommandManager().executeWithPrefix(source,"function douluo:gameplay/god/ring_done");
            if (CombatEvents.score(p,"dl_god_ring")<1) {
                CombatEvents.meditation(p,style(a),0,1);
                GOD_RETRY_AT.put(a.uuid,gameMs(p)+5000L);
                actionbar(p,"§c神赐魂环未能归位，请检查神位考验与数据包。");
                return;
            }
            p.removeScoreboardTag("dl_god_ring_pending");
            GOD_RETRY_AT.remove(a.uuid);
            return;
        }
        int slot=findRing(p,a.cmd,a.year,a.sp);
        if (slot<0 || CombatEvents.score(p,"dl_rings")!=a.slot-1
                || CombatEvents.score(p,"dl_power")<10*a.slot) {
            CombatEvents.meditation(p,style(a),0,1);
            actionbar(p,slot<0?"§c魂环已不在背包中，吸收取消。":"§c魂环位或魂力发生变化，吸收取消。");
            return;
        }
        ItemStack item=p.getInventory().getStack(slot);
        int finalYear=RingMeta.boundYear(a.sp,a.year);
        runCmd(server,"scoreboard players set #ring_yr dl_tmp "+finalYear);
        runCmd(server,"scoreboard players set #ring_sp dl_tmp "+a.sp);
        CombatEvents.score(p,"dl_tmp_q",MathHelper.clamp(a.tier,1,5));
        server.getCommandManager().executeWithPrefix(source,"function douluo:gameplay/ring/absorb_ok");
        if (CombatEvents.score(p,"dl_rings")!=a.slot || CombatEvents.score(p,"dl_ring"+a.slot)<1) {
            CombatEvents.score(p,"dl_tmp_q",0);
            CombatEvents.meditation(p,style(a),0,1);
            actionbar(p,"§c魂环位写入失败，魂环未消耗。请检查数据包。");
            return;
        }
        item.decrement(1);
        p.getInventory().markDirty();
        try {
            playSoundAt(a.world, p.getX(), p.getY() + 1.0, p.getZ(), "douluo:ring_absorb", "master", 1.0f, 1.28f);
            a.world.playSound(null, p.getX(), p.getY() + 1.0, p.getZ(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE,
                    SoundCategory.PLAYERS, 0.85f, 1.0f);
            if (!a.god) {
                String label = a.sp>0?RingMeta.speciesName(a.sp):"魂环";
                actionbar(p,"§e第 "+a.slot+" 环归位  §f"+label+(finalYear>0?"  §6"+RingMeta.fmtYear(finalYear)+" 年":""));
            }
        } catch (Throwable ignored) {
        }
    }

    /** P2 风险模式：受击打断。 */
    public static void interrupt(ServerPlayerEntity p, String reason) {
        if (p == null) return;
        Absorb a = ACTIVE.get(p.getUuid());
        if (a == null) return;
        cancelInternal(p, a, true);
        actionbar(p, a.god?"§e入定中断 · 神赐魂环保留，5 秒后重试":"§e入定中断 · 魂环保留在背包");
        try {
            playSoundAt(a.world, p.getX(), p.getY() + 1.0, p.getZ(), "minecraft:block.beacon.deactivate", "master", 0.8f, 0.6f);
        } catch (Throwable ignored) {
        }
    }

    private static void cancelInternal(ServerPlayerEntity p, Absorb a, boolean wasInterrupt) {
        if (!ACTIVE.remove(a.uuid, a)) return;
        CombatEvents.meditation(p,style(a),0,1);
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
            GOD_RETRY_AT.put(a.uuid, gameMs(p) + 5000L);
        }
    }

    /** An interrupted save can contain the pose/tag but no live ritual. Preserve the item and divine quest. */
    static void restorePlayer(ServerPlayerEntity p){
        var a=ACTIVE.get(p.getUuid());
        if(a!=null && a.player==p)return;
        if(a!=null)ACTIVE.remove(p.getUuid(),a);
        START_AT.remove(p.getUuid());
        if(p.removeScoreboardTag("dl_absorbing")){
            if(p.getPose()==EntityPose.SITTING)p.setPose(EntityPose.STANDING);
            sendSyncZero(p);
        }
    }

    /** 离线/停服清理：不留实体与标签，神赐魂环 pending 保留以便下次进入自动重来。 */
    public static void onDisconnect(ServerPlayerEntity p) {
        if (p == null) return;
        try {
            Absorb a = ACTIVE.get(p.getUuid());
            if (a != null && a.player != p) return;
            if (a != null && ACTIVE.remove(a.uuid, a)) {
                CombatEvents.meditation(p,style(a),0,1);
                p.getCommandTags().remove("dl_absorbing");
                p.setPose(EntityPose.STANDING);
                sendSyncZero(p);
                if (a.god) GOD_RETRY_AT.put(p.getUuid(), gameMs(p) + 5000L);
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
                        CombatEvents.meditation(p,style(a),0,1);
                        p.getCommandTags().remove("dl_absorbing");
                        p.setPose(EntityPose.STANDING);
                        sendSyncZero(p);
                        if (a.god) GOD_RETRY_AT.put(p.getUuid(), gameMs(p) + 5000L);
                    }
                }
            }
            ACTIVE.clear();
            GOD_RETRY_AT.clear();
            START_AT.clear();
        } catch (Throwable ignored) {
        }
    }

    static int findRing(ServerPlayerEntity p, int cmd, int year, int sp) {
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
                return i;
            }
        } catch (RuntimeException ignored) {
        }
        return -1;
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