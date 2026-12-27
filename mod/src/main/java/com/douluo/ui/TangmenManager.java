package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * v1.3.0 唐门系统：绝学秘籍（被动）、唐门暗器（右键释放）、秘境令传送。
 * 鬼影迷踪由 Combat Roll 模组（默认 V 键闪避）承担。
 */
public final class TangmenManager {
    private TangmenManager() {}

    private static final String SCORE_TM_PASSIVE = "dl_tm_passive";
    public static final int PASSIVE_BIT_ZIJI = 1;
    public static final int PASSIVE_BIT_XUANYU = 2;
    public static final int PASSIVE_BIT_KONGHE = 4;

    private static final ConcurrentHashMap<UUID, Long> USE_CD = new ConcurrentHashMap<>();
    private static final ConcurrentHashMap<UUID, Long> TOKEN_CD = new ConcurrentHashMap<>();

    /** 统一入口：返回 true 表示该物品已被模组逻辑消费/处理，应阻止雪球投掷。 */
    public static boolean handleUse(ServerPlayerEntity player, ItemStack held) {
        if (held == null || held.isEmpty()) return false;
        int cmd = CustomItems.cmdOf(held);
        if (cmd <= 0) return false;
        // V1.4.1 7B：药圃玉简 / 冰火阴阳培育新物品
        if (cmd == CustomItems.CMD_HERB_TABLET || cmd == CustomItems.CMD_HERB_SHUANGLIAN || cmd == CustomItems.CMD_HERB_YINZHI
                || cmd == CustomItems.CMD_BINGXIN_PILL || cmd == CustomItems.CMD_CHIYANG_PILL || cmd == CustomItems.CMD_YINYANG_POWDER) {
            return HerbGardenManager.handleUse(player, held, cmd);
        }
        if (SoulBoneData.isBoneCmd(cmd) || SoulBoneData.isBoxCmd(cmd) || cmd == SoulBoneData.CMD_BOX_RANDOM
                || cmd == CustomItems.CMD_BONE_SHARD || cmd == SoulBoneData.CMD_LEGACY_BONE
                || cmd == CustomItems.CMD_HERB_QILUO || cmd == CustomItems.CMD_HERB_BING
                || cmd == CustomItems.CMD_HERB_HUO || cmd == CustomItems.CMD_HERB_SHUIXIAN
                || cmd == CustomItems.CMD_HERB_WANGCHUAN || cmd == CustomItems.CMD_PILL) {
            return SoulBoneManager.handleUse(player, held);
        }
        MinecraftServer server = player.getServer();
        if (server == null) return false;
        if (SoulToolData.tierOfCmd(cmd) > 0) {
            return SoulToolManager.handleItemUse(server, player, held);
        }
        return switch (cmd) {
            case CustomItems.CMD_ZIJI -> learnManual(server, player, held, PASSIVE_BIT_ZIJI, "紫极魔瞳",
                    "永久气运 +1.0，并获得常驻夜视");
            case CustomItems.CMD_XUANYU -> learnManual(server, player, held, PASSIVE_BIT_XUANYU, "玄玉手",
                    "永久护甲韧性 +1.0、攻击伤害 +0.5");
            case CustomItems.CMD_KONGHE -> learnManual(server, player, held, PASSIVE_BIT_KONGHE, "控鹤擒龙",
                    "永久击退抗性 +8%、移动速度 +1%");
            case CustomItems.CMD_TOKEN -> useToken(server, player);
            case CustomItems.CMD_XIUJIAN -> useXiujian(server, player, held);
            case CustomItems.CMD_LIANHUA -> useLianhua(server, player, held);
            case CustomItems.CMD_TANGLIAN -> useTanglian(server, player, held);
            default -> false;
        };
    }

    private static boolean learnManual(MinecraftServer server, ServerPlayerEntity player, ItemStack held,
                                       int bit, String name, String effect) {
        if (SoulBoneManager.readScore(player, "dl_awakened") != 1) {
            player.sendMessage(Text.literal("§c你尚未觉醒武魂，无法研习唐门绝学。"), true);
            return true;
        }
        int mask = SoulBoneManager.readScore(player, SCORE_TM_PASSIVE);
        if ((mask & bit) != 0) {
            player.sendMessage(Text.literal("§6你已研习过《" + name + "》，无需重复使用（秘籍未消耗）。"), false);
            return true;
        }
        SoulBoneManager.setScore(server, player, SCORE_TM_PASSIVE, mask | bit);
        SoulBoneManager.consumeOne(player, held);
        SoulBoneManager.applyBonuses(player, true);
        player.sendMessage(Text.literal("§d研习唐门绝学《" + name + "》成功：" + effect + "。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 0.7f, 1.25f);
        player.getServerWorld().spawnParticles(ParticleTypes.ENCHANT, player.getX(), player.getY() + 1.4, player.getZ(),
                30, 0.6, 0.8, 0.6, 0.5);
        return true;
    }

    private static boolean useToken(MinecraftServer server, ServerPlayerEntity player) {
        long now = System.currentTimeMillis();
        Long next = TOKEN_CD.get(player.getUuid());
        if (next != null && now < next) {
            return true;
        }
        var key = net.minecraft.registry.RegistryKey.of(net.minecraft.registry.RegistryKeys.WORLD,
                new net.minecraft.util.Identifier("douluo", "tangmen_realm"));
        var realm = server.getWorld(key);
        if (player.getServerWorld() == realm) {
            player.sendMessage(Text.literal("§7已在唐门秘境。"), true);
            return true;
        }
        if (DialogBridge.inCombatZone(player)) {
            player.sendMessage(Text.literal("§7战场与试炼期间无法使用唐门秘境令。请先退出当前挑战。"), true);
            return true;
        }
        if (realm != null && player.isAlive() && !player.isSpectator()) {
            TOKEN_CD.put(player.getUuid(), now + 1500L);
            player.teleport(realm, 0.5, -16.0, 24.5, 180.0f, 0.0f);
            // tangmen/second_tick also performs this check for players arriving by other means.
            var manager = server.getCommandFunctionManager();
            manager.getFunction(new net.minecraft.util.Identifier("douluo", "gameplay/tangmen/ensure_realm"))
                    .ifPresent(f -> manager.execute(f, player.getCommandSource().withLevel(2).withSilent()));
            player.sendMessage(Text.literal("§6唐门秘境令泛起微光，你被传送至 §e唐门遗址§6。"), false);
            player.getServerWorld().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.ENTITY_ENDERMAN_TELEPORT, SoundCategory.PLAYERS, 0.8f, 1.2f);
        } else {
            player.sendMessage(Text.literal("§c唐门秘境尚未加载，请稍后再试。"), true);
        }
        return true;
    }

    private static boolean weaponCooldown(ServerPlayerEntity player, long ms, String name) {
        long now = System.currentTimeMillis();
        Long next = USE_CD.get(player.getUuid());
        if (next != null && now < next) {
            player.sendMessage(Text.literal("§7" + name + "冷却中…"), true);
            return true;
        }
        USE_CD.put(player.getUuid(), now + ms);
        return false;
    }

    private static boolean useXiujian(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {
        if (weaponCooldown(player, 450L, "袖箭匣")) return true;
        ServerWorld world = player.getServerWorld();
        Vec3d eye = player.getEyePos();
        Vec3d dir = player.getRotationVec(1.0f).normalize();
        LivingEntity target = findRayTarget(player, 22.0, 1.6);
        Vec3d hit = target != null ? target.getPos().add(0, target.getHeight() * 0.55, 0) : StrikeArea.limit(player, eye, eye.add(dir.multiply(14.0)));
        double dist = hit.distanceTo(eye);
        for (double d = 1.0; d <= dist; d += 0.7) {
            Vec3d p = eye.add(dir.multiply(d));
            world.spawnParticles(ParticleTypes.CRIT, p.x, p.y, p.z, 2, 0.05, 0.05, 0.05, 0.0);
        }
        int power = SoulBoneManager.readScore(player, "dl_power");
        if (target != null && target.damage(world.getDamageSources().playerAttack(player), (float) (8.0 + power * 0.25))) {
            target.addVelocity(dir.x * 0.2, 0.05, dir.z * 0.2);
            target.velocityModified = true;
        }
        world.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.ENTITY_ARROW_SHOOT, SoundCategory.PLAYERS, 0.75f, 1.5f);
        SoulBoneManager.consumeOne(player, held);
        return true;
    }

    private static boolean useLianhua(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {
        if (weaponCooldown(player, 1600L, "暴雨梨花针")) return true;
        ServerWorld world = player.getServerWorld();
        Vec3d eye = player.getEyePos();
        Vec3d dir = player.getRotationVec(1.0f).normalize();
        Vec3d center = StrikeArea.limit(player, eye, eye.add(dir.multiply(9.0)));
        LivingEntity primary = findRayTarget(player, 20.0, 2.2);
        if (primary != null) {
            center = primary.getPos().add(0, primary.getHeight() * 0.5, 0);
        }
        int power = SoulBoneManager.readScore(player, "dl_power");
        for (LivingEntity e : targetsAround(world, player, center, 6.5)) {
            if (!e.damage(world.getDamageSources().playerAttack(player), (float) (14.0 + power * 0.4))) continue;
            e.addStatusEffect(new StatusEffectInstance(StatusEffects.POISON, 100, 1, false, true));
            e.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 60, 0, false, true));
        }
        for (int i = 0; i < 36; i++) {
            double a = i * 0.55;
            world.spawnParticles(ParticleTypes.CRIT, center.x + Math.cos(a) * 1.5, center.y + 0.3, center.z + Math.sin(a) * 1.5,
                    1, 0.1, 0.4, 0.1, 0.05);
        }
        world.spawnParticles(ParticleTypes.SWEEP_ATTACK, center.x, center.y, center.z, 6, 1.8, 0.6, 1.8, 0.0);
        world.playSound(null, center.x, center.y, center.z, SoundEvents.ENTITY_ARROW_SHOOT, SoundCategory.PLAYERS, 1.0f, 0.8f);
        world.playSound(null, center.x, center.y, center.z, SoundEvents.BLOCK_TRIPWIRE_CLICK_ON, SoundCategory.PLAYERS, 1.0f, 1.4f);
        SoulBoneManager.consumeOne(player, held);
        return true;
    }

    private static boolean useTanglian(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {
        if (weaponCooldown(player, 4500L, "佛怒唐莲")) return true;
        ServerWorld world = player.getServerWorld();
        Vec3d eye = player.getEyePos();
        Vec3d dir = player.getRotationVec(1.0f).normalize();
        LivingEntity primary = findRayTarget(player, 24.0, 2.6);
        Vec3d center = primary != null ? primary.getPos().add(0, primary.getHeight() * 0.5, 0) : StrikeArea.limit(player, eye, eye.add(dir.multiply(12.0)));
        int power = SoulBoneManager.readScore(player, "dl_power");
        for (LivingEntity e : targetsAround(world, player, center, 9.0)) {
            if (!e.damage(world.getDamageSources().playerAttack(player), (float) (30.0 + power * 0.9))) continue;
            e.setOnFireFor(5);
            Vec3d push = e.getPos().subtract(center);
            if (push.lengthSquared() < 0.01) push = dir;
            push = push.normalize();
            e.addVelocity(push.x * 1.2, 0.45, push.z * 1.2);
            e.velocityModified = true;
        }
        world.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, center.x, center.y, center.z, 1, 0.0, 0.0, 0.0, 0.0);
        world.spawnParticles(ParticleTypes.FLAME, center.x, center.y, center.z, 80, 2.4, 1.4, 2.4, 0.12);
        world.spawnParticles(ParticleTypes.SMOKE, center.x, center.y, center.z, 40, 2.8, 1.6, 2.8, 0.08);
        world.playSound(null, center.x, center.y, center.z, SoundEvents.ENTITY_GENERIC_EXPLODE, SoundCategory.PLAYERS, 1.0f, 0.85f);
        SoulBoneManager.consumeOne(player, held);
        return true;
    }

    private static LivingEntity findRayTarget(ServerPlayerEntity player, double range, double tolerance) {
        ServerWorld world = player.getServerWorld();
        Vec3d origin = player.getEyePos();
        Vec3d dir = player.getRotationVec(1.0f).normalize();
        Box box = player.getBoundingBox().expand(range, range, range);
        LivingEntity best = null;
        double bestT = Double.MAX_VALUE;
        for (LivingEntity e : world.getEntitiesByClass(LivingEntity.class, box, entity -> StrikeArea.enemy(player, entity))) {
            Vec3d to = e.getPos().add(0, e.getHeight() * 0.5, 0).subtract(origin);
            double t = to.dotProduct(dir);
            if (t < 0.5 || t > range) continue;
            double perp = to.subtract(dir.multiply(t)).length();
            if (perp <= tolerance + e.getWidth() * 0.5 && t < bestT && StrikeArea.visible(player, origin, origin.add(to))) {
                bestT = t;
                best = e;
            }
        }
        return best;
    }

    private static List<LivingEntity> targetsAround(ServerWorld world, ServerPlayerEntity player, Vec3d center, double radius) {
        List<LivingEntity> out = new ArrayList<>();
        Box box = new Box(center.x - radius, center.y - radius, center.z - radius,
                center.x + radius, center.y + radius, center.z + radius);
        for (LivingEntity e : world.getEntitiesByClass(LivingEntity.class, box, entity -> StrikeArea.enemy(player, entity))) {
            Vec3d c = e.getPos().add(0, e.getHeight() * 0.5, 0);
            if (c.squaredDistanceTo(center) <= radius * radius && StrikeArea.visible(player, center, c)) {
                out.add(e);
            }
        }
        return out;
    }

    public static void clear(UUID uuid) {
        USE_CD.remove(uuid);
        TOKEN_CD.remove(uuid);
    }
}
