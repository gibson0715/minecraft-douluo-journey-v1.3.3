package com.douluo.ui;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.decoration.InteractionEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ThreadLocalRandom;

/**
 * v1.3.4 魂环悬浮掉落：
 * - 魂兽/Boss 死亡后不再生成普通雪球掉落物，而在原地生成「一格高、旋转漂浮、按年份配色」的魂环；
 * - 击杀者 60 秒优先拾取，5 分钟后消失（最后 30 秒闪烁），附近最多 40 枚（超过时移除最旧的）；
 * - 靠近按 V（可改键）或准星对准右键拾取，只有拾取后才进入背包；
 * - 元数据写入 InteractionEntity 的自定义名（不可见），重启/重载后附近玩家扫描即可恢复；视觉由 ItemDisplay 承担。
 */
public final class RingDropManager {
    public static final String NAME_PREFIX = "dl_ring_drop|";
    public static final String TAG = "dl_ring_drop";
    public static final int EXPIRE_MS = 300_000;      // 5 分钟
    public static final int OWNER_MS = 60_000;       // 击杀者 60 秒优先
    public static final int MAX_NEARBY = 40;         // 附近上限 40
    private static final double NEAR_RADIUS = 48.0;
    private static final double UPDATE_RADIUS = 32.0;
    private static final float RING_SCALE = 2.25f;
    private static final float VIEW_RANGE = 28.0f;

    private static final class Drop {
        InteractionEntity inter;
        DisplayEntity.ItemDisplayEntity display;
        ServerWorld world;
        int year;
        int sp;
        int tier;
        UUID owner;
        long ownerUntil;
        long expireAt;
        long bornAt;
        int lastBlink = -1;
    }

    private static final Map<UUID, Drop> BY_INTERACTION = new ConcurrentHashMap<>();

    private RingDropManager() {
    }

    public static int visualTier(int year) {
        if (year >= 1_000_000) return 6;
        int t = RingMeta.tierOfYear(year);
        return t <= 0 ? 1 : Math.min(5, t);
    }

    private static String buildName(int year, int sp, int tier, UUID owner, long ownerUntil, long expireAt,
                                    long bornAt, String id) {
        return NAME_PREFIX + year + "|" + sp + "|" + tier + "|" + (owner == null ? "-" : owner.toString())
                + "|" + ownerUntil + "|" + expireAt + "|" + bornAt + "|" + id;
    }

    /** 魂兽死亡时调用：在死亡位置附近生成一枚悬浮魂环，并把原版雪球掉落物移除。 */
    public static void spawnAt(ServerWorld world, Vec3d pos, int year, int sp, int tier, ServerPlayerEntity killer) {
        try {
            if (world == null || pos == null) return;
            if (killer != null && killer.isSpectator()) killer = null;
            long now = System.currentTimeMillis();
            int safeYear = Math.max(1, year);
            int safeSp = Math.max(0, sp);
            int safeTier = MathHelper.clamp(tier <= 0 ? Math.max(1, RingMeta.tierOfYear(safeYear)) : tier, 1, 5);

            recoverNear(world, pos, 32.0, now);
            enforceCap(world, pos, now);

            double groundY = pos.y;
            double sx = pos.x;
            double sz = pos.z;
            int baseX = MathHelper.floor(sx);
            int baseZ = MathHelper.floor(sz);
            int baseY = MathHelper.floor(pos.y);
            for (int dy = 0; dy <= 10; dy++) {
                BlockPos bp = new BlockPos(baseX, baseY - dy, baseZ);
                if (!world.getBlockState(bp).isAir()) {
                    groundY = bp.getY() + 1.0;
                    break;
                }
            }
            double interY = groundY + 0.75;
            double ringY = groundY + 1.02;
            UUID owner = killer == null ? null : killer.getUuid();
            long ownerUntil = owner == null ? 0L : now + OWNER_MS;
            long expireAt = now + EXPIRE_MS;
            String id = Long.toString(ThreadLocalRandom.current().nextLong() & 0x7fffffffffffffffL, 36);
            String name = buildName(safeYear, safeSp, safeTier, owner, ownerUntil, expireAt, now, id);

            InteractionEntity inter = new InteractionEntity(EntityType.INTERACTION, world);
            inter.setPosition(sx, interY, sz);
            inter.setCustomName(Text.literal(name));
            inter.setCustomNameVisible(false);
            inter.setNoGravity(true);
            inter.setInvulnerable(true);
            inter.addCommandTag(TAG);
            if (!world.spawnEntity(inter)) {
                inter.discard();
                return;
            }
            DisplayEntity.ItemDisplayEntity display = spawnVisual(world, sx, ringY, sz, name, visualTier(safeYear));
            Drop d = new Drop();
            d.inter = inter;
            d.display = display;
            d.world = world;
            d.year = safeYear;
            d.sp = safeSp;
            d.tier = safeTier;
            d.owner = owner;
            d.ownerUntil = ownerUntil;
            d.expireAt = expireAt;
            d.bornAt = now;
            BY_INTERACTION.put(inter.getUuid(), d);

            // 生成时的小光效
            try {
                world.spawnParticles(new net.minecraft.particle.DustParticleEffect(tierVec(safeTier), 1.0f),
                        sx, ringY, sz, 10, 0.45, 0.15, 0.45, 0.01);
                world.playSound(null, sx, ringY, sz, SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,
                        SoundCategory.NEUTRAL, 0.45f, 0.8f + safeTier * 0.08f);
            } catch (Throwable ignored) {
            }
        } catch (Throwable ignored) {
        }
    }

    private static ItemStack visualStack(int visualTier) {
        ItemStack stack = new ItemStack(Items.AMETHYST_SHARD);
        stack.getOrCreateNbt().putInt("CustomModelData", 4800 + MathHelper.clamp(visualTier, 1, 6));
        return stack;
    }

    private static DisplayEntity.ItemDisplayEntity spawnVisual(ServerWorld world, double x, double y, double z,
                                                               String name, int visualTier) {
        DisplayEntity.ItemDisplayEntity d = new DisplayEntity.ItemDisplayEntity(EntityType.ITEM_DISPLAY, world);
        d.setPosition(x, y, z);
        d.setNoGravity(true);
        d.setInvulnerable(true);
        d.addCommandTag(TAG);
        d.setCustomName(Text.literal(name));
        d.setCustomNameVisible(false);
        d.getStackReference(0).set(visualStack(visualTier));
        SkillFxManager.applyDisplayEx(d, x, y, z, RING_SCALE, RING_SCALE, RING_SCALE, 0f, 0f, false, VIEW_RANGE);
        if (!world.spawnEntity(d)) {
            d.discard();
        }
        return d;
    }

    private static org.joml.Vector3f tierVec(int tier) {
        return switch (MathHelper.clamp(tier, 1, 6)) {
            case 1 -> new org.joml.Vector3f(0.94f, 0.96f, 1.0f);
            case 2 -> new org.joml.Vector3f(1.0f, 0.84f, 0.24f);
            case 3 -> new org.joml.Vector3f(0.76f, 0.36f, 1.0f);
            case 4 -> new org.joml.Vector3f(0.30f, 0.06f, 0.42f);
            case 5 -> new org.joml.Vector3f(1.0f, 0.16f, 0.16f);
            default -> new org.joml.Vector3f(1.0f, 0.80f, 0.22f);
        };
    }

    private static void enforceCap(ServerWorld world, Vec3d pos, long now) {
        List<Drop> nearby = new ArrayList<>();
        for (Iterator<Map.Entry<UUID, Drop>> it = BY_INTERACTION.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, Drop> en = it.next();
            Drop d = en.getValue();
            if (d.inter == null || d.inter.isRemoved()) {
                if (d.display != null) d.display.discard();
                it.remove();
                continue;
            }
            if (d.world != world) continue;
            if (now >= d.expireAt) {
                discard(d);
                it.remove();
                continue;
            }
            if (d.inter.getPos().squaredDistanceTo(pos) <= NEAR_RADIUS * NEAR_RADIUS) {
                nearby.add(d);
            }
        }
        nearby.sort(Comparator.comparingLong(o -> o.bornAt));
        while (nearby.size() >= MAX_NEARBY) {
            Drop old = nearby.remove(0);
            discard(old);
            BY_INTERACTION.remove(old.inter.getUuid());
        }
    }

    private static void discard(Drop d) {
        try {
            if (d.display != null && !d.display.isRemoved()) d.display.discard();
        } catch (Throwable ignored) {
        }
        try {
            if (d.inter != null && !d.inter.isRemoved()) d.inter.discard();
        } catch (Throwable ignored) {
        }
    }

    public static void tick(MinecraftServer server) {
        if (server == null) return;
        long now = System.currentTimeMillis();
        int tick = server.getTicks();
        List<ServerPlayerEntity> players = server.getPlayerManager().getPlayerList();

        for (Iterator<Map.Entry<UUID, Drop>> it = BY_INTERACTION.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, Drop> en = it.next();
            Drop d = en.getValue();
            if (d.inter == null || d.inter.isRemoved()) {
                if (d.display != null && !d.display.isRemoved()) d.display.discard();
                it.remove();
                continue;
            }
            ServerWorld world = d.world;
            if (world == null) {
                it.remove();
                continue;
            }
            if (now >= d.expireAt) {
                try {
                    world.spawnParticles(ParticleTypes.SMOKE, d.inter.getX(), d.inter.getY() + 0.3, d.inter.getZ(),
                            8, 0.3, 0.3, 0.3, 0.01);
                } catch (Throwable ignored) {
                }
                discard(d);
                it.remove();
                continue;
            }
            // 仅在附近有玩家时更新视觉（省性能）
            ServerPlayerEntity near = null;
            for (ServerPlayerEntity pl : players) {
                if (pl.getWorld() == world
                        && pl.squaredDistanceTo(d.inter.getX(), d.inter.getY(), d.inter.getZ()) <= UPDATE_RADIUS * UPDATE_RADIUS) {
                    near = pl;
                    break;
                }
            }
            if (near == null) {
                // 远离玩家时冻结视觉更新，并只在实际不可见时改状态，避免每 tick 发送实体元数据包
                if (d.display != null && !d.display.isRemoved() && d.display.isInvisible()) {
                    d.display.setInvisible(false);
                }
                d.lastBlink = -1;
                continue;
            }
            if (d.display == null || d.display.isRemoved()) {
                d.display = spawnVisual(world, d.inter.getX(), d.inter.getY() + 0.27, d.inter.getZ(),
                        d.inter.getCustomName() == null ? "" : d.inter.getCustomName().getString(), visualTier(d.year));
            }
            long remain = d.expireAt - now;
            int blink = 0;
            if (remain <= 30_000L) {
                blink = ((remain / 150L) % 2L == 0L) ? 1 : 0;
            }
            if (d.lastBlink != blink) {
                d.lastBlink = blink;
                if (d.display != null) d.display.setInvisible(blink == 1);
            }
            // v1.3.4 性能：旋转/浮动视觉每 2 tick 更新一次（10Hz），减少 ItemDisplay 整包 NBT 回写开销
            if (d.display != null && !d.display.isRemoved() && (tick & 1) == 0) {
                double bob = 0.055 * Math.sin(tick * 0.08 + (d.bornAt % 1000) * 0.01);
                float scale = RING_SCALE * (1.0f + 0.035f * MathHelper.sin(tick * 0.065f + (d.bornAt % 997) * 0.01f));
                float yaw = (tick * 4.4f + (d.bornAt % 360)) % 360.0f;
                SkillFxManager.applyDisplayEx(d.display, d.inter.getX(), d.inter.getY() + 0.27 + bob,
                        d.inter.getZ(), scale, scale, scale, yaw, 0f, false, VIEW_RANGE);
            }
        }

        // 每 40 tick 在玩家附近扫描一次持久化实体，恢复重启/重载后的魂环掉落（降低附近 NPC/实体的查询频率）
        if (tick % 40 == 0) {
            for (ServerPlayerEntity pl : players) {
                if (pl.getWorld() instanceof ServerWorld w) {
                    recoverNear(w, pl.getPos(), 32.0, now);
                }
            }
        }
    }

    private static void recoverNear(ServerWorld world, Vec3d center, double radius, long now) {
        try {
            Box box = new Box(center, center).expand(radius, 24.0, radius);
            List<InteractionEntity> list = world.getEntitiesByClass(InteractionEntity.class, box,
                    e -> e.getCustomName() != null && e.getCustomName().getString().startsWith(NAME_PREFIX));
            for (InteractionEntity inter : list) {
                if (inter == null || inter.isRemoved()) continue;
                if (BY_INTERACTION.containsKey(inter.getUuid())) continue;
                Drop d = parse(world, inter, now);
                if (d == null) {
                    inter.discard();
                    continue;
                }
                if (now >= d.expireAt) {
                    discard(d);
                    continue;
                }
                BY_INTERACTION.put(inter.getUuid(), d);
            }
        } catch (Throwable ignored) {
        }
    }

    private static Drop parse(ServerWorld world, InteractionEntity inter, long now) {
        try {
            Text cn = inter.getCustomName();
            if (cn == null) return null;
            String s = cn.getString();
            if (!s.startsWith(NAME_PREFIX)) return null;
            String[] p = s.split("\\|");
            // dl_ring_drop|year|sp|tier|owner|ownerUntil|expire|born|id
            if (p.length < 9) return null;
            int year = Integer.parseInt(p[1]);
            int sp = Integer.parseInt(p[2]);
            int tier = Integer.parseInt(p[3]);
            UUID owner = "-".equals(p[4]) ? null : UUID.fromString(p[4]);
            long ownerUntil = Long.parseLong(p[5]);
            long expire = Long.parseLong(p[6]);
            long born = Long.parseLong(p[7]);
            Drop d = new Drop();
            d.inter = inter;
            d.world = world;
            d.year = Math.max(1, year);
            d.sp = Math.max(0, sp);
            d.tier = MathHelper.clamp(tier <= 0 ? Math.max(1, RingMeta.tierOfYear(d.year)) : tier, 1, 5);
            d.owner = owner;
            d.ownerUntil = ownerUntil;
            d.expireAt = expire;
            d.bornAt = born;
            DisplayEntity.ItemDisplayEntity display = null;
            try {
                List<DisplayEntity.ItemDisplayEntity> ds = world.getEntitiesByClass(
                        DisplayEntity.ItemDisplayEntity.class,
                        new Box(inter.getPos(), inter.getPos()).expand(3.0, 3.0, 3.0),
                        e -> e.getCustomName() != null && s.equals(e.getCustomName().getString()));
                if (!ds.isEmpty()) display = ds.get(0);
            } catch (Throwable ignored) {
            }
            if (display == null || display.isRemoved()) {
                display = spawnVisual(world, inter.getX(), inter.getY() + 0.27, inter.getZ(), s, visualTier(d.year));
            }
            d.display = display;
            return d;
        } catch (Throwable ignored) {
            return null;
        }
    }

    /** 服务端校验并执行拾取（V 键或准星右键都走这里）。 */
    public static boolean tryPickup(ServerPlayerEntity player, int entityId) {
        if (player == null || player.isSpectator()) return false;
        if (SoulRingAbsorbManager.isAbsorbing(player) || player.getCommandTags().contains("dl_in_dialog")) return false;
        try {
            ServerWorld world = player.getServerWorld();
            InteractionEntity inter = null;
            if (entityId >= 0 && world.getEntityById(entityId) instanceof InteractionEntity byId) {
                inter = byId;
            } else {
                // V 键 / 右键未指定实体：就近寻找 5.5 格内最近的一枚悬浮魂环
                double best = 5.5 * 5.5;
                for (Drop d : BY_INTERACTION.values()) {
                    if (d.world != world || d.inter == null || d.inter.isRemoved()) continue;
                    double dsq = d.inter.squaredDistanceTo(player);
                    if (dsq <= best) {
                        best = dsq;
                        inter = d.inter;
                    }
                }
                if (inter == null) {
                    recoverNear(world, player.getPos(), 8.0, System.currentTimeMillis());
                    for (Drop d : BY_INTERACTION.values()) {
                        if (d.world != world || d.inter == null || d.inter.isRemoved()) continue;
                        double dsq = d.inter.squaredDistanceTo(player);
                        if (dsq <= best) {
                            best = dsq;
                            inter = d.inter;
                        }
                    }
                }
            }
            if (inter == null || inter.isRemoved()) return false;
            Text cn = inter.getCustomName();
            if (cn == null || !cn.getString().startsWith(NAME_PREFIX)) return false;
            if (inter.squaredDistanceTo(player) > 6.0 * 6.0) return false;
            long now = System.currentTimeMillis();
            Drop d = BY_INTERACTION.get(inter.getUuid());
            if (d == null) {
                d = parse(world, inter, now);
                if (d == null) return false;
                BY_INTERACTION.put(inter.getUuid(), d);
            }
            if (d.inter == null || d.inter.isRemoved()) {
                BY_INTERACTION.remove(inter.getUuid());
                return false;
            }
            if (now >= d.expireAt) {
                discard(d);
                BY_INTERACTION.remove(inter.getUuid());
                player.sendMessageToClient(Text.literal("§7这枚魂环已经消散了。"), true);
                return true;
            }
            if (d.owner != null && !d.owner.equals(player.getUuid()) && now < d.ownerUntil) {
                long left = Math.max(1L, (d.ownerUntil - now + 999L) / 1000L);
                player.sendMessageToClient(Text.literal("§c这枚魂环由击杀者优先拾取，还需等待 " + left + " 秒。"), true);
                return true;
            }
            ItemStack stack = new ItemStack(Items.SNOWBALL, 1);
            int year = d.year > 0 ? d.year : RingMeta.defaultYearForTier(d.tier);
            RingMeta.writeRingItem(stack, year, d.sp);
            if (!player.getInventory().insertStack(stack)) {
                player.sendMessageToClient(Text.literal("§c背包已满，无法拾取魂环。"), true);
                return true;
            }
            discard(d);
            BY_INTERACTION.remove(inter.getUuid());
            try {
                world.spawnParticles(new net.minecraft.particle.DustParticleEffect(tierVec(visualTier(year)), 1.0f),
                        inter.getX(), inter.getY() + 0.3, inter.getZ(), 18, 0.5, 0.3, 0.5, 0.02);
                world.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                        SoundEvents.ENTITY_ITEM_PICKUP, SoundCategory.PLAYERS, 0.8f, 1.15f);
            } catch (Throwable ignored) {
            }
            player.sendMessageToClient(Text.literal("§a已拾取 ")
                    .append(Text.literal(RingMeta.TIER_NAMES[MathHelper.clamp(visualTier(year), 1, 5)]
                            + "魂环·" + RingMeta.speciesName(d.sp) + "（" + RingMeta.fmtYear(year) + "年）")
                            .formatted(Formatting.YELLOW)), true);
            return true;
        } catch (Throwable ignored) {
            return false;
        }
    }

    public static void clearAll() {
        // 不停服销毁世界实体：重启后由 recoverNear 从实体自定义名恢复；
        // 但当前会话的 ItemDisplay 若还在内存中保留，则由世界正常保存。
        BY_INTERACTION.clear();
    }
}