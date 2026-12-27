package com.douluo.ui;

import net.minecraft.entity.attribute.EntityAttribute;
import net.minecraft.entity.attribute.EntityAttributeInstance;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardCriterion;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;

import java.nio.charset.StandardCharsets;
import java.util.List;
import java.lang.ref.WeakReference;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * v1.3.0 魂骨系统服务端：
 * - 六部位（头/躯干/左臂/右臂/左腿/右腿）各保存年份品质与属性倾向（dl_sb_q0..5 / dl_sb_a0..5）
 * - 右键魂骨吸收，高品质可替换低品质并返还旧魂骨；魂骨匣随机开出魂骨
 * - 将魂骨 + 仙草首次炼化 + 唐门被动汇总为持久属性修饰符
 * - 长按 ").append(Text.keybind("key.douluoui.soulbone")).append(" 呼出魂骨技侧栏，滚轮选择部位后松开释放对应魂骨技（各部位独立冷却 8 秒）
 */
public final class SoulBoneManager {
    private SoulBoneManager() {}

    private static final String[] Q_SCORES = {"dl_sb_q0", "dl_sb_q1", "dl_sb_q2", "dl_sb_q3", "dl_sb_q4", "dl_sb_q5"};
    private static final String[] A_SCORES = {"dl_sb_a0", "dl_sb_a1", "dl_sb_a2", "dl_sb_a3", "dl_sb_a4", "dl_sb_a5"};
    private static final String SCORE_MIGRATED = "dl_sb_migrated";
    private static final String SCORE_HERB_MASK = "dl_herb_mask";
    private static final String SCORE_TM_PASSIVE = "dl_tm_passive";
    private static final String SCORE_LEGACY_COUNT = "dl_bone";

    // A respawn may reuse both UUID and numerical entity ID (Entity.equals).
    private record Bonus(WeakReference<ServerPlayerEntity> owner, double[] values) {}
    private static final Map<UUID, Bonus> BONUS_CACHE = new HashMap<>();

    private static double[] cached(ServerPlayerEntity player) {
        Bonus bonus = BONUS_CACHE.get(player.getUuid());
        return bonus != null && bonus.owner.get() == player ? bonus.values : null;
    }

    private static final UUID[] PASSIVE_UUIDS = new UUID[8];
    static {
        for (int i = 0; i < PASSIVE_UUIDS.length; i++) {
            PASSIVE_UUIDS[i] = UUID.nameUUIDFromBytes(("douluo:passive_bonus_" + i).getBytes(StandardCharsets.UTF_8));
        }
    }

    public static long herbBonusMask(ServerPlayerEntity player) {
        return readScore(player, SCORE_HERB_MASK) & 0x1FL;
    }

    public static long tangmenPassiveMask(ServerPlayerEntity player) {
        return readScore(player, SCORE_TM_PASSIVE) & 0x7L;
    }

    public static int qualityOf(ServerPlayerEntity player, int part) {
        part = SoulBoneData.clampPart(part);
        return Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, readScore(player, Q_SCORES[part])));
    }

    public static int attrOf(ServerPlayerEntity player, int part) {
        return Math.floorMod(readScore(player, A_SCORES[SoulBoneData.clampPart(part)]), SoulBoneData.ATTR_COUNT);
    }

    public static int readScore(ServerPlayerEntity player, String objective) {
        MinecraftServer server = player.getServer();
        if (server == null) {
            return 0;
        }
        Scoreboard sb = server.getScoreboard();
        ScoreboardObjective obj = sb.getObjective(objective);
        if (obj == null) {
            return 0;
        }
        var score = sb.getPlayerScore(player.getName().getString(), obj);
        return score == null ? 0 : score.getScore();
    }

    public static void setScore(MinecraftServer server, ServerPlayerEntity player, String name, int value) {
        Scoreboard sb = server.getScoreboard();
        ScoreboardObjective obj = sb.getObjective(name);
        if (obj == null) {
            obj = sb.addObjective(name, ScoreboardCriterion.DUMMY, Text.literal(name),
                    ScoreboardCriterion.RenderType.INTEGER);
        }
        sb.getPlayerScore(player.getName().getString(), obj).setScore(value);
    }

    /** 玩家每次上线/每 5 tick 调用：旧存档魂骨迁移 + 属性汇总 + 夜视被动。 */
    public static void tick(MinecraftServer server) {
        if (server.getTicks() % 5 != 0) {
            return;
        }
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            try {
                migrateLegacy(player);
                applyBonuses(player, false);
                if (server.getTicks() % 40 == 0 && (readScore(player, SCORE_TM_PASSIVE) & 1) != 0) {
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.NIGHT_VISION, 420, 0, true, false, true));
                }
            } catch (Throwable ignored) {
            }
        }
    }

    private static void migrateLegacy(ServerPlayerEntity player) {
        int legacy = readScore(player, SCORE_LEGACY_COUNT);
        if (legacy <= 0 || readScore(player, SCORE_MIGRATED) != 0) {
            return;
        }
        MinecraftServer server = player.getServer();
        if (server == null) {
            return;
        }
        int equipped = 0;
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            if (qualityOf(player, i) > 0) {
                equipped++;
            }
        }
        if (equipped == 0) {
            // 旧版魂骨（一次吸收给抗性+力量）统一迁移为千年躯干骨·生命
            setScore(server, player, Q_SCORES[1], 2);
            setScore(server, player, A_SCORES[1], 6);
            setScore(server, player, SCORE_LEGACY_COUNT, 1);
            player.sendMessage(Text.literal("§6[魂骨迁移] 检测到旧版魂骨，已自动转化为 §e千年·躯干骨·生命§6；按 ").append(Text.keybind("key.douluoui.panel")).append(" 打开魂师面板→魂骨 查看属性。"), false);
        }
        setScore(server, player, SCORE_MIGRATED, 1);
    }

    /** 汇总魂骨、仙草与唐门被动，写入持久属性修饰符。 */
    public static void applyBonuses(ServerPlayerEntity player, boolean force) {
        double[] total = new double[8];
        for (int part = 0; part < SoulBoneData.PART_COUNT; part++) {
            int q = qualityOf(player, part);
            if (q <= 0) {
                continue;
            }
            double[] b = SoulBoneData.bonus(part, q, attrOf(player, part));
            for (int i = 0; i < 8; i++) {
                total[i] += b[i];
            }
        }
        long herb = herbBonusMask(player);
        // v1.3.0 战力平衡：仙草生命加成下调（绮罗郁金香 +0.5，望穿秋水露 +1.0）
        if ((herb & 1) != 0) total[0] += 0.5;            // 绮罗郁金香
        if ((herb & 2) != 0) total[1] += 1.0;            // 八角玄冰草
        if ((herb & 4) != 0) total[3] += 0.5;            // 烈火杏娇疏
        if ((herb & 8) != 0) total[4] += 0.0015;         // 水仙玉肌骨
        if ((herb & 16) != 0) total[0] += 1.0;           // 望穿秋水露
        long tm = tangmenPassiveMask(player);
        if ((tm & 1) != 0) total[7] += 1.0;              // 紫极魔瞳
        if ((tm & 2) != 0) { total[2] += 1.0; total[3] += 0.5; } // 玄玉手
        if ((tm & 4) != 0) { total[6] += 0.08; total[4] += 0.001; } // 控鹤擒龙
        if (total[6] > 0.35) {
            total[6] = 0.35;
        }
        double[] prev = cached(player);
        if (!force && prev != null && java.util.Arrays.equals(prev, total)) {
            return;
        }
        EntityAttribute[] attrs = {
                EntityAttributes.GENERIC_MAX_HEALTH,
                EntityAttributes.GENERIC_ARMOR,
                EntityAttributes.GENERIC_ARMOR_TOUGHNESS,
                EntityAttributes.GENERIC_ATTACK_DAMAGE,
                EntityAttributes.GENERIC_MOVEMENT_SPEED,
                EntityAttributes.GENERIC_ATTACK_SPEED,
                EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE,
                EntityAttributes.GENERIC_LUCK
        };
        for (int i = 0; i < attrs.length; i++) {
            applyAttr(player, attrs[i], PASSIVE_UUIDS[i], "douluo.soulbone." + i, total[i]);
        }
        BONUS_CACHE.put(player.getUuid(), new Bonus(new WeakReference<>(player), total));
    }

    private static void applyAttr(ServerPlayerEntity player, EntityAttribute attribute, UUID uuid, String name, double amount) {
        EntityAttributeInstance inst = player.getAttributeInstance(attribute);
        if (inst == null) {
            return;
        }
        EntityAttributeModifier old = inst.getModifier(uuid);
        if (old != null && Math.abs(old.getValue() - amount) < 0.00005) {
            return;
        }
        if (old != null) {
            inst.removeModifier(uuid);
        }
        if (amount > 0.00001) {
            inst.addPersistentModifier(new EntityAttributeModifier(uuid, name, amount, EntityAttributeModifier.Operation.ADDITION));
        }
    }

    /** 玩家右键模组接管的物品时调用；返回 true 表示已处理并应阻止投掷雪球。 */
    public static boolean handleUse(ServerPlayerEntity player, ItemStack held) {
        int cmd = CustomItems.cmdOf(held);
        if (cmd <= 0) {
            return false;
        }
        MinecraftServer server = player.getServer();
        if (server == null) {
            return false;
        }
        if (SoulBoneData.isBoneCmd(cmd)) {
            return absorbBone(server, player, held, cmd);
        }
        if (SoulBoneData.isBoxCmd(cmd)) {
            return openBox(server, player, held, SoulBoneData.boxQuality(cmd));
        }
        if (cmd == SoulBoneData.CMD_BOX_RANDOM) {
            // v1.3.2：5 碎片融合出的未定品阶魂骨匣，开启时按 40/30/15/10/5 掷品质
            int rolled = rollRandomQuality(player);
            player.sendMessage(Text.literal("§6魂骨匣灵光流转……"), true);
            return openBox(server, player, held, rolled);
        }
        switch (cmd) {
            case CustomItems.CMD_BONE_SHARD -> {
                return fuseShards(server, player);
            }
            case SoulBoneData.CMD_LEGACY_BONE -> {
                consumeOne(player, held);
                giveOrDrop(player, CustomItems.makeStack(SoulBoneData.CMD_BOX_BASE, 1));
                player.sendMessage(Text.literal("§6旧版魂骨已重铸为 §e百年魂骨匣§6，右键开启。"), false);
                return true;
            }
            case CustomItems.CMD_HERB_QILUO -> {
                return useQiluo(server, player, held);
            }
            case CustomItems.CMD_HERB_BING, CustomItems.CMD_HERB_HUO, CustomItems.CMD_HERB_SHUIXIAN, CustomItems.CMD_HERB_WANGCHUAN -> {
                return useRareHerb(server, player, held, cmd);
            }
            case CustomItems.CMD_PILL -> {
                return usePill(player, held);
            }
            default -> {
                return false;
            }
        }
    }

    private static boolean absorbBone(MinecraftServer server, ServerPlayerEntity player, ItemStack held, int cmd) {
        int part = SoulBoneData.partFromCmd(cmd);
        int q = SoulBoneData.qualityFromCmd(cmd);
        int attr = CustomItems.cmdOf(held) == cmd && held.hasNbt() && held.getNbt().contains("dl_sb_attr")
                ? Math.floorMod(held.getNbt().getInt("dl_sb_attr"), SoulBoneData.ATTR_COUNT)
                : player.getRandom().nextInt(SoulBoneData.ATTR_COUNT);
        int oldQ = qualityOf(player, part);
        if (oldQ >= q) {
            String msg = oldQ == q
                    ? "§c该部位已吸收同品质魂骨；如需更换，请使用更高年份魂骨。"
                    : "§c该部位已吸收更高年份魂骨，无法用低年份魂骨替换。";
            player.sendMessage(Text.literal(msg), true);
            return true;
        }
        int oldAttr = attrOf(player, part);
        if (oldQ > 0) {
            giveOrDrop(player, CustomItems.makeBone(part, oldQ, oldAttr));
            player.sendMessage(Text.literal("§7已卸下旧魂骨：" + SoulBoneData.boneName(part, oldQ, oldAttr) + "（已放回背包）"), false);
        }
        setScore(server, player, Q_SCORES[part], q);
        setScore(server, player, A_SCORES[part], attr);
        int count = 0;
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            if (qualityOf(player, i) > 0) count++;
        }
        setScore(server, player, SCORE_LEGACY_COUNT, count);
        if (readScore(player, SCORE_MIGRATED) == 0) {
            setScore(server, player, SCORE_MIGRATED, 1);
        }
        consumeOne(player, held);
        applyBonuses(player, true);
        List<String> lines = SoulBoneData.describeBonus(part, q, attr);
        player.sendMessage(Text.literal("§6吸收魂骨：" + SoulBoneData.QUALITY_COLOR_CODES[q - 1] + SoulBoneData.boneName(part, q, attr)
                + " §7→ §f" + String.join("、", lines) + " §d｜魂骨技：" + SoulBoneData.skillName(part) + "（长按 ").append(Text.keybind("key.douluoui.soulbone")).append(" 呼出侧栏，滚轮选择后松开释放）"), false);
        ServerWorld w = player.getServerWorld();
        w.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.ITEM_TOTEM_USE, SoundCategory.PLAYERS, 0.55f, 1.45f);
        w.spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1.0, player.getZ(),
                24, 0.5, 0.8, 0.5, 0.15);
        return true;
    }

    /** v1.3.2：按权重 40/30/15/10/5 掷出魂骨匣品质（1..5）。 */
    public static int rollRandomQuality(ServerPlayerEntity player) {
        int roll = player.getRandom().nextInt(100) + 1;
        int acc = 0;
        for (int q = 1; q <= SoulBoneData.QUALITY_TIERS; q++) {
            acc += SoulBoneData.RANDOM_BOX_WEIGHTS[q - 1];
            if (roll <= acc) return q;
        }
        return 1;
    }

    private static boolean openBox(MinecraftServer server, ServerPlayerEntity player, ItemStack held, int q) {
        int part = player.getRandom().nextInt(SoulBoneData.PART_COUNT);
        int attr = player.getRandom().nextInt(SoulBoneData.ATTR_COUNT);
        consumeOne(player, held);
        ItemStack bone = CustomItems.makeBone(part, q, attr);
        giveOrDrop(player, bone);
        player.sendMessage(Text.literal("§6开启" + SoulBoneData.QUALITY_NAMES[SoulBoneData.clampQ(q) - 1]
                + "魂骨匣：获得 " + SoulBoneData.QUALITY_COLOR_CODES[SoulBoneData.clampQ(q) - 1]
                + SoulBoneData.boneName(part, q, attr) + "§6！右键吸收。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.BLOCK_CHEST_OPEN, SoundCategory.PLAYERS, 0.8f, 1.2f);
        return true;
    }

    private static boolean fuseShards(MinecraftServer server, ServerPlayerEntity player) {
        int have = countCmd(player, CustomItems.CMD_BONE_SHARD);
        if (have < 5) {
            player.sendMessage(Text.literal("§c融合魂骨需要 5 枚魂骨碎片（当前持有 " + have + " 枚）。"), true);
            return true;
        }
        removeCmd(player, CustomItems.CMD_BONE_SHARD, 5);
        giveOrDrop(player, CustomItems.makeStack(SoulBoneData.CMD_BOX_RANDOM, 1));
        player.sendMessage(Text.literal("§6五枚魂骨碎片已融合为 §e魂骨匣§6：右键开启，§a40%§6百年 / §b30%§6千年 / §d15%§6万年 / §610%§6十万年 / §c5%§6百万年。"), false);
        return true;
    }

    /** V1.5.0 审计 P0-8：重生后清掉魂骨加成缓存，下一 tick 按实际魂骨重算（防死亡掉落魂骨后加成残留）。 */
    public static void forgetBonus(java.util.UUID uuid) {
        BONUS_CACHE.remove(uuid);
    }

    private static boolean useQiluo(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {
        if (readScore(player, "dl_awakened") != 1) {
            player.sendMessage(Text.literal("§c你尚未觉醒武魂，无法炼化仙草。"), true);
            return true;
        }
        var source = player.getCommandSource().withLevel(2).withSilent();
        if (server.getCommandManager().executeWithPrefix(source, "function douluo:gameplay/train/refresh") <= 0) {
            player.sendMessage(Text.literal("§c无法读取修炼上限，仙草未消耗，请检查数据包。"), true);
            return true;
        }
        int power = readScore(player, "dl_power");
        int cap = readScore(player, "dl_cap");
        if (cap <= 0) {
            player.sendMessage(Text.literal("§c修炼上限异常，仙草未消耗，请检查数据包。"), true);
            return true;
        }
        if (power >= cap) {
            player.sendMessage(Text.literal("§6魂力已达当前上限 Lv." + power + " / " + cap + "，仙草药力无处可纳（未消耗）。"), false);
            return true;
        }
        int exp = readScore(player, "dl_exp");
        server.getCommandManager().executeWithPrefix(source, "function douluo:gameplay/train/gain_30");
        // Level-up spends experience immediately, so check both authoritative scores.
        if (readScore(player, "dl_exp") <= exp && readScore(player, "dl_power") <= power) {
            player.sendMessage(Text.literal("§c修为未增加，仙草未消耗，请检查数据包。"), true);
            return true;
        }
        consumeOne(player, held);
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 20 * 30, 2, true, true, true));
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 20 * 8, 1, true, true, true));
        long mask = herbBonusMask(player);
        if ((mask & 1L) == 0) {
            setScore(server, player, SCORE_HERB_MASK, (int) (mask | 1L));
            player.sendMessage(Text.literal("§d炼化仙草·绮罗郁金香：修为 +30，并永久获得 最大生命 +0.5（首次炼化）。"), false);
        } else {
            player.sendMessage(Text.literal("§d服下仙草·绮罗郁金香：修为 +30，并获得护盾与再生。"), false);
        }
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.BLOCK_BREWING_STAND_BREW, SoundCategory.PLAYERS, 0.8f, 1.2f);
        player.getServerWorld().spawnParticles(ParticleTypes.TOTEM_OF_UNDYING, player.getX(), player.getY() + 1.0, player.getZ(),
                30, 0.6, 1.0, 0.6, 0.15);
        applyBonuses(player, true);
        return true;
    }

    public static final int HERB_BIT_QILUO = 1;
    public static final int HERB_BIT_BING = 2;
    public static final int HERB_BIT_HUO = 4;
    public static final int HERB_BIT_SHUIXIAN = 8;
    public static final int HERB_BIT_WANGCHUAN = 16;

    private static boolean useRareHerb(MinecraftServer server, ServerPlayerEntity player, ItemStack held, int cmd) {
        if (readScore(player, "dl_awakened") != 1) {
            player.sendMessage(Text.literal("§c你尚未觉醒武魂，无法炼化仙草。"), true);
            return true;
        }
        int bit;
        String name;
        String bonus;
        switch (cmd) {
            case CustomItems.CMD_HERB_BING -> { bit = HERB_BIT_BING; name = "仙草·八角玄冰草"; bonus = "永久护甲 +1"; }
            case CustomItems.CMD_HERB_HUO -> { bit = HERB_BIT_HUO; name = "仙草·烈火杏娇疏"; bonus = "永久攻击伤害 +0.5"; }
            case CustomItems.CMD_HERB_SHUIXIAN -> { bit = HERB_BIT_SHUIXIAN; name = "仙草·水仙玉肌骨"; bonus = "永久移动速度 +1.5%"; }
            default -> { bit = HERB_BIT_WANGCHUAN; name = "仙草·望穿秋水露"; bonus = "永久最大生命 +1"; }
        }
        long mask = herbBonusMask(player);
        if ((mask & bit) != 0) {
            player.sendMessage(Text.literal("§6你已炼化过" + name + "，药力不会再次叠加（仙草未消耗，可留作收藏）。"), false);
            return true;
        }
        setScore(server, player, SCORE_HERB_MASK, (int) (mask | bit));
        consumeOne(player, held);
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 20 * 10, 1, true, true, true));
        applyBonuses(player, true);
        player.sendMessage(Text.literal("§d首次炼化 " + name + "：获得 " + bonus + "（永久生效）。"), false);
        player.getServerWorld().playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                SoundEvents.BLOCK_BREWING_STAND_BREW, SoundCategory.PLAYERS, 0.8f, 1.35f);
        player.getServerWorld().spawnParticles(ParticleTypes.END_ROD, player.getX(), player.getY() + 1.0, player.getZ(),
                24, 0.5, 0.9, 0.5, 0.05);
        return true;
    }

    private static boolean usePill(ServerPlayerEntity player, ItemStack held) {
        consumeOne(player, held);
        player.heal(8.0f);
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 20 * 15, 1, true, true, true));
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 20 * 60, 1, true, true, true));
        player.getServerWorld().spawnParticles(ParticleTypes.HAPPY_VILLAGER, player.getX(), player.getY() + 1.0, player.getZ(),
                18, 0.5, 0.8, 0.5, 0.1);
        player.sendMessage(Text.literal("§a服下冰火玉露丸：回复生命，获得再生与伤害吸收。"), true);
        return true;
    }

    /** 旧版空包/兼容入口：选当前品质最高（同品质按部位顺序）的已吸收魂骨释放。 */
    public static void castActive(MinecraftServer server, ServerPlayerEntity player) {
        int bestPart = -1;
        int bestQ = 0;
        for (int part = 0; part < SoulBoneData.PART_COUNT; part++) {
            int q = qualityOf(player, part);
            if (q > bestQ) {
                bestQ = q;
                bestPart = part;
            }
        }
        if (bestPart < 0) {
            player.sendMessage(Text.literal("§c你尚未吸收任何魂骨，右键魂骨或魂骨匣获取魂骨。"), true);
            return;
        }
        BoneActions.start(player, bestPart, bestQ);
    }

    /** v1.3.1 魂骨技侧栏：按客户端滚轮选中的部位（0..5）释放对应魂骨技；part 无效时退回自动选最高品质。 */
    public static void castSelected(MinecraftServer server, ServerPlayerEntity player, int part) {
        if (part < 0 || part >= SoulBoneData.PART_COUNT) {
            castActive(server, player);
            return;
        }
        int q = qualityOf(player, part);
        if (q <= 0) {
            player.sendMessage(Text.literal("§c" + SoulBoneData.PART_NAMES[part] + "尚未吸收魂骨，无法释放其魂骨技。"), true);
            return;
        }
        BoneActions.start(player, part, q);
    }

    public static void clear(UUID uuid) {
        BONUS_CACHE.remove(uuid);
    }

    public static int countCmd(ServerPlayerEntity player, int cmd) {
        int n = 0;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (!st.isEmpty() && CustomItems.cmdOf(st) == cmd) {
                n += st.getCount();
            }
        }
        return n;
    }

    public static boolean removeCmd(ServerPlayerEntity player, int cmd, int count) {
        int left = count;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size() && left > 0; i++) {
            ItemStack st = inv.getStack(i);
            if (st.isEmpty() || CustomItems.cmdOf(st) != cmd) continue;
            int take = Math.min(left, st.getCount());
            st.decrement(take);
            left -= take;
        }
        return left <= 0;
    }

    public static void giveOrDrop(ServerPlayerEntity player, ItemStack stack) {
        if (stack.isEmpty()) return;
        player.getInventory().offerOrDrop(stack);
    }

    public static void consumeOne(ServerPlayerEntity player, ItemStack held) {
        // 创造模式也消耗，避免测试时误以为无限；统一从主手扣除 1
        if (held != null && !held.isEmpty()) {
            held.decrement(1);
        }
    }

    /** +1 attack point from gear contributes 1%, capped for comparison with ring growth. */
    public static double combatBonus(ServerPlayerEntity player) {
        double[] attributes=cached(player);
        return attributes==null?0:Math.min(.25,Math.max(0,attributes[3]*.01));
    }
}
