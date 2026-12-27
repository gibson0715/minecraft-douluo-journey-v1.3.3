package com.douluo.ui;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.passive.AbstractHorseEntity;
import net.minecraft.entity.passive.IronGolemEntity;
import net.minecraft.entity.passive.SnowGolemEntity;
import net.minecraft.entity.passive.TameableEntity;
import net.minecraft.entity.passive.VillagerEntity;
import net.minecraft.entity.passive.WanderingTraderEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtFloat;
import net.minecraft.nbt.NbtList;
import net.minecraft.registry.Registries;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.ChunkPos;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.Difficulty;
import net.minecraft.world.Heightmap;
import net.minecraft.world.World;
import net.minecraft.world.biome.Biome;
import net.minecraft.world.chunk.WorldChunk;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/**
 * v15 魂兽生态管理器（服务端）：
 * 1) 16 种 S 级 3D 精模魂兽全部改用隐形实体载体（Ravager/Zoglin/Spider/Husk），按物种体型匹配碰撞箱，
 *    玩家能真实碰撞、击退、被攻击，彻底替代原版自然生物；
 * 2) v22：魂兽只在「主世界野外」与「森林」生成（极北之地与各城池不再生成）；
 *    森林（星斗大森林/猎魂森林/落日森林/冰火两仪眼/皇家狩猎场）与野外拥有不同的物种池：
 *    野外只生成常见种，森林拥有野外没有的 11 种专属品种；
 *    v23：数量调整为「正常偏多」——森林 96 格内约 68 只、进入立刻铺 18 只；野外 96 格内约 26 只、进入立刻铺 10 只；
 * 3) 修复植被（草/蕨/花/雪层）挡住生成位置导致“星斗大森林一只魂兽都看不见”的问题：
 *    允许落在可替换植被上并自动清理该格植被；
 *    v23：修复随整合包分发的「斗罗大陆」预生成地图 NO_LEAVES 高度图为空值（恒为 384）导致 getTopY 越界、
 *    整张地图（含星斗大森林）永远刷不出魂兽的问题——改为自上而下扫描树冠下的真实可站立地面，不再依赖 NO_LEAVES 高度图；
 *    v25：每 2 tick 清除魂兽载体身上的发光效果（Glowing 会把隐形载体渲染成一圈原版生物轮廓，即玩家看到的“透明模型”）；
 *    同时魂兽不再挂发光、也不再套任何透明壳模型；魂技的发光选择器也排除了 dl_soulbeast 标签；
 * 4) 主动清理生态区内残留的原版自然生物（保留村民、商人、铁傀儡、雪傀儡、已驯服宠物与命名生物）与远离玩家的自然魂兽；
 * 5) 提供 /douluo_beast spawn|list|clear 命令（v28：spawn 可带年份参数，如 /douluo_beast spawn man_face_spider 2260）。
 * 6) v28：魂兽年份个体化——每只魂兽出生时就在物种年份区间内确定自己的年份（同种魂兽可能 128 年也可能 2260 年），
 *    写入 dl_beast_year&lt;年份&gt; / dl_beast_agetier&lt;档位&gt; 标签并显示在名条上；血量、攻击、击杀经验、
 *    掉落魂环的年份与档位全部取自这只魂兽自己的年份（掉落不再是“随机 roll 年份”）。
 */
public final class SoulBeastManager {
    public static final String[] SPECIES = {
            "mandala_snake", "man_face_spider", "ghost_wolf",
            "phoenix_tail_snake", "earth_bear", "ice_snow_fox",
            "amethyst_wing_lion", "gale_wolf", "icefield_scorpion", "purple_thunder_eagle",
            "dark_gold_bear", "crypt_spider_empress", "polar_snow_ape", "soul_eater_flower",
            "golden_crocodile_king", "xuanbing_snake_emperor"
    };

    /** 与资源包 rp_entities.py 模型 CMD 一一对应。 */
    private static final Map<String, Integer> MODEL_CMD = new HashMap<>();
    /**
     * v26 敌对魂兽名单：只有这几种魂兽会主动攻击靠近的玩家（保留凶险感）；
     * 其余 11 种全部为中立魂兽——玩家不攻击它们就不会主动攻击（被玩家打中后进入 30 秒激怒状态）。
     */
    private static final java.util.Set<String> HOSTILE_KEYS = java.util.Set.of(
            "man_face_spider", "icefield_scorpion", "dark_gold_bear", "crypt_spider_empress", "soul_eater_flower");
    /** v26 中立魂兽被玩家攻击后的激怒到期时间（毫秒时间戳）。 */
    private static final Map<java.util.UUID, Long> PROVOKED_UNTIL = new HashMap<>();
    private static final long PROVOKE_MS = 30_000L;
    private static final Map<String, Integer> TIER = new HashMap<>();
    private static final Map<String, Double> SCALE = new HashMap<>();
    private static final Map<String, Double> RAW_YMIN = new HashMap<>();
    private static final Map<String, Double> RAW_HEIGHT = new HashMap<>();
    private static final Map<String, String> DISPLAY_NAME = new HashMap<>();
    private static final Map<String, EntityType<? extends MobEntity>> CARRIER = new HashMap<>();
    /** 物种对应的载体碰撞箱（宽×高），用于校验/调试。 */
    private static final Map<String, String> CARRIER_DESC = new HashMap<>();

    private static final Map<UUID_KEY, Long> LAST_SPAWN_MS = new HashMap<>();
    /** 记录玩家上一 tick 所在生态键（森林含区域+层；荒野/NONE），用于判断“进入区域”。 */
    private static final Map<UUID_KEY, String> LAST_ZONE = new HashMap<>();
    /** 记录玩家上次检测位置，用于识别同一层内远距离传送（同样按新进入处理）。 */
    private static final Map<UUID_KEY, Vec3d> LAST_POS = new HashMap<>();
    /** B 区域共享配额：每个「森林区域+层」全局共享最后一次渐进补刷时间（毫秒）。 */
    private static final Map<String, Long> REGION_LAST_SPAWN_MS = new HashMap<>();

    /** 生态分区：决定生成密度、刷新速度、物种池与魂兽年份上限（v36 等级分层，V1.3.1 加入中层）。 */
    private enum ZoneKind {
        NONE, WILD, FOREST_OUTER, FOREST_MIDDLE, FOREST_CORE
    }

    /** 三大森林 + 皇家狩猎场（区域共享配额按这个粒度划分）。 */
    private enum ForestRegion {
        XINGDOU("星斗大森林"), HUNT("猎魂森林"), LUORI("落日森林"), ROYAL("皇家狩猎场");

        final String cn;

        ForestRegion(String cn) {
            this.cn = cn;
        }
    }

    /** 每个「森林区域+层」的共享配额配置（v1.3.1：密度降为原先 1/3，7 分钟渐进补满，进区首刷 1/3）。 */
    private static final class ZoneConfig {
        final int cap;
        final long intervalMs;
        final int batch;
        final int burst;
        final double minDist;
        final double maxDist;
        final int attempts;

        ZoneConfig(int cap, long intervalMs, int batch, int burst,
                   double minDist, double maxDist, int attempts) {
            this.cap = cap;
            this.intervalMs = intervalMs;
            this.batch = batch;
            this.burst = burst;
            this.minDist = minDist;
            this.maxDist = maxDist;
            this.attempts = attempts;
        }
    }

    /** v1.3.1 主世界野外：每名玩家 96 格内上限 4（原 12 的 1/3），进入先铺 2 只，每 105 秒渐进补 1 只（7 分钟补满）。 */
    private static final ZoneConfig WILD_CFG = new ZoneConfig(4, 105000L, 1, 2, 8.0, 48.0, 30);
    /**
     * v1.3.1 三大森林·三层共享配额（区域+层全局共享，多玩家不叠加）：
     * 外层百年 cap 8（原 24 的 1/3）、中层千年 cap 9（原约 27 的 1/3）、核心万年以上 cap 10（原 30 的 1/3）；
     * interval = 420000ms / cap，7 分钟从空慢慢补满；进区小首刷 ceil(cap/3) 只（3/3/4），不整波刷满。
     */
    private static final ZoneConfig FOREST_OUTER_CFG = new ZoneConfig(8, 52500L, 1, 3, 5.0, 44.0, 32);
    private static final ZoneConfig FOREST_MIDDLE_CFG = new ZoneConfig(9, 46667L, 1, 3, 6.0, 44.0, 34);
    private static final ZoneConfig FOREST_CORE_CFG = new ZoneConfig(10, 42000L, 1, 4, 6.0, 44.0, 36);

    private static final class UUID_KEY {
        final java.util.UUID id;

        UUID_KEY(java.util.UUID id) {
            this.id = id;
        }

        @Override
        public boolean equals(Object o) {
            return o instanceof UUID_KEY k && k.id.equals(id);
        }

        @Override
        public int hashCode() {
            return id.hashCode();
        }
    }

    private static void reg(String key, int cmd, int tier, double scale, double rawYMin, double rawHeight,
                            String name, String color, EntityType<? extends MobEntity> carrier, String carrierDesc) {
        MODEL_CMD.put(key, cmd);
        TIER.put(key, tier);
        SCALE.put(key, scale);
        RAW_YMIN.put(key, rawYMin);
        RAW_HEIGHT.put(key, rawHeight);
        DISPLAY_NAME.put(key, "\u00a7" + color + name);
        CARRIER.put(key, carrier);
        CARRIER_DESC.put(key, carrierDesc);
    }

    static {
        //                                     cmd  tier scale  yMin  rawH   name             color carrier                 hitbox
        reg("mandala_snake", 6000, 1, 1.20, 0.2, 1.213, "曼陀罗蛇", "7", EntityType.ZOGLIN, "1.40×1.40");
        reg("man_face_spider", 6001, 1, 1.30, 2.6, 0.744, "人面魔蛛", "7", EntityType.SPIDER, "1.40×0.90");
        reg("ghost_wolf", 6002, 1, 1.25, 0.0, 1.225, "幽冥狼", "7", EntityType.ZOGLIN, "1.40×1.40");
        reg("phoenix_tail_snake", 6003, 2, 1.25, 0.2, 1.250, "凤尾鸡冠蛇", "a", EntityType.HUSK, "0.60×1.95");
        reg("earth_bear", 6004, 2, 1.55, 0.0, 1.200, "大地暴熊", "a", EntityType.ZOGLIN, "1.40×1.40");
        reg("ice_snow_fox", 6005, 2, 1.15, 0.0, 1.225, "冰晶雪狐", "a", EntityType.ZOGLIN, "1.40×1.40");
        reg("amethyst_wing_lion", 6006, 3, 1.55, 0.0, 1.212, "紫晶翼狮", "9", EntityType.RAVAGER, "1.95×2.20");
        reg("gale_wolf", 6007, 3, 1.30, 0.0, 1.225, "疾风魔狼", "9", EntityType.ZOGLIN, "1.40×1.40");
        reg("icefield_scorpion", 6008, 3, 1.50, 3.8, 0.900, "冰原冰蝎", "9", EntityType.SPIDER, "1.40×0.90");
        reg("purple_thunder_eagle", 6009, 3, 1.45, 1.8, 1.150, "紫雷鹰", "9", EntityType.RAVAGER, "1.95×2.20");
        reg("dark_gold_bear", 6010, 4, 1.90, 0.0, 1.350, "暗金恐爪熊", "5", EntityType.RAVAGER, "1.95×2.20");
        reg("crypt_spider_empress", 6011, 4, 1.65, 3.0, 0.875, "地穴蛛皇", "5", EntityType.RAVAGER, "1.95×2.20");
        reg("polar_snow_ape", 6012, 4, 1.80, 0.0, 1.337, "极北雪猿", "5", EntityType.RAVAGER, "1.95×2.20");
        reg("soul_eater_flower", 6013, 4, 1.45, 0.2, 1.288, "噬魂妖花", "5", EntityType.HUSK, "0.60×1.95");
        reg("golden_crocodile_king", 6014, 5, 1.55, 0.0, 0.725, "黄金鳄王", "6", EntityType.SPIDER, "1.40×0.90");
        reg("xuanbing_snake_emperor", 6015, 5, 1.50, 0.2, 1.400, "玄冰蛇皇", "6", EntityType.HUSK, "0.60×1.95");
    }

    // v1.3.0 战力平衡：魂兽按梯度整体加强（各阶血量/攻击约 ×1.3~1.4），与玩家削弱后的数值匹配
    private static final double[][] TIER_STATS = {
            {40.0, 5.0, 0.28},   // t1
            {75.0, 8.5, 0.29},   // t2
            {130.0, 12.5, 0.30}, // t3
            {210.0, 17.0, 0.31}, // t4
            {330.0, 22.0, 0.32}  // t5
    };

    /**
     * v28：年份档位 → 魂兽本体强度倍率（在物种基础属性之上再乘）：
     * 十年 0.90 ｜ 百年 1.05 ｜ 千年 1.30 ｜ 万年 1.60 ｜ 十万年 2.00（v1.3.0 梯度上调）。
     * 同种魂兽年份越高，血量与攻击越高（128 年的百年人面魔蛛弱于 2260 年的千年人面魔蛛）。
     */
    private static final double[] AGE_STAT_MUL = {1.0, 0.90, 1.05, 1.30, 1.60, 2.00};

    /** v1.3.0：Boss 击杀对同维度 80 格内玩家的修为奖励（1000~5000，按挑战难度梯度划分）。 */
    private static final Map<String, Integer> BOSS_CULTIVATION = Map.ofEntries(
            Map.entry("hu_lie_na", 1000), Map.entry("xie_yue", 1000),
            Map.entry("yan", 1100), Map.entry("tang_san", 1300),
            Map.entry("ice_scorpion", 1600),
            Map.entry("deep_sea_whale", 2000), Map.entry("gu_rong", 2000),
            Map.entry("tang_hao", 2400), Map.entry("bo_sai_xi", 2900),
            Map.entry("bi_dong", 3300), Map.entry("tang_chen", 3800),
            Map.entry("titan_ape", 5000), Map.entry("azure_bull_python", 5000),
            Map.entry("tangmen_trial", 2000), Map.entry("garden_guardian", 2500));

    /** v28：读取魂兽个体的年份（0 = 旧存档魂兽尚未补年份）。 */
    public static int beastYearOf(Entity e) {
        for (String t : e.getCommandTags()) {
            if (t.startsWith("dl_beast_year")) {
                try {
                    return Integer.parseInt(t.substring("dl_beast_year".length()));
                } catch (NumberFormatException ignored) {
                }
            }
        }
        return 0;
    }

    /**
     * v28：把「个体年份」套用到魂兽身上——写年份 / 年龄档位标签、刷新名条（带年份与档位）、
     * 按年份档位重算血量与攻击（fullHeal=true 新生成回满；false 旧存档补年份时保持血量比例）。
     */
    private static void applyBeastAge(MobEntity carrier, String key, int year, boolean fullHeal) {
        Integer speciesTier = TIER.get(key);
        if (speciesTier == null) return;
        int ageTier = MathHelper.clamp(RingMeta.tierOfYear(year), 1, 5);
        carrier.getCommandTags().removeIf(t -> t.startsWith("dl_beast_year") || t.startsWith("dl_beast_agetier"));
        carrier.addCommandTag("dl_beast_year" + year);
        carrier.addCommandTag("dl_beast_agetier" + ageTier);
        carrier.setCustomName(Text.literal(RingMeta.beastNameplate(DISPLAY_NAME.get(key), year)));
        carrier.setCustomNameVisible(true);
        double[] st = TIER_STATS[MathHelper.clamp(speciesTier - 1, 0, TIER_STATS.length - 1)];
        double mul = AGE_STAT_MUL[ageTier];
        float oldMax = carrier.getMaxHealth();
        float ratio = fullHeal || oldMax <= 0.0f ? 1.0f : MathHelper.clamp(carrier.getHealth() / oldMax, 0.05f, 1.0f);
        if (carrier.getAttributeInstance(EntityAttributes.GENERIC_MAX_HEALTH) != null) {
            float newMax = (float) (st[0] * mul);
            carrier.getAttributeInstance(EntityAttributes.GENERIC_MAX_HEALTH).setBaseValue(newMax);
            carrier.setHealth(fullHeal ? newMax : Math.max(1.0f, newMax * ratio));
        }
        if (carrier.getAttributeInstance(EntityAttributes.GENERIC_ATTACK_DAMAGE) != null) {
            carrier.getAttributeInstance(EntityAttributes.GENERIC_ATTACK_DAMAGE).setBaseValue(st[1] * mul);
        }
        if (carrier.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED) != null) {
            carrier.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED).setBaseValue(st[2]);
        }
    }

    private SoulBeastManager() {
    }

    public static void init() {
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            var id=new UUID_KEY(h.player.getUuid());
            LAST_ZONE.remove(id);LAST_POS.remove(id);LAST_SPAWN_MS.remove(id);
        });
        net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STOPPED.register(s->{
            LAST_ZONE.clear();LAST_POS.clear();LAST_SPAWN_MS.clear();
            REGION_LAST_SPAWN_MS.clear();PROVOKED_UNTIL.clear();
        });
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) -> {
            dispatcher.register(CommandManager.literal("douluo_beast")
                .requires(src -> src.hasPermissionLevel(2))
                    .then(CommandManager.literal("spawn")
                            .then(CommandManager.argument("species", StringArgumentType.word())
                                    .suggests(SUGGESTIONS)
                                    .executes(ctx -> {
                                        String key = StringArgumentType.getString(ctx, "species").toLowerCase(Locale.ROOT);
                                        if (!MODEL_CMD.containsKey(key)) {
                                            ctx.getSource().sendError(Text.literal("未知魂兽：" + key));
                                            return 0;
                                        }
                                        Vec3d pos = ctx.getSource().getPosition();
                                        MobEntity beast = spawnAt(ctx.getSource().getWorld(), key,
                                                pos.x, pos.y, pos.z, true, ctx.getSource().getWorld().getRandom(), 0);
                                        if (beast == null) {
                                            ctx.getSource().sendError(Text.literal("此处无法生成魂兽"));
                                            return 0;
                                        }
                                        ctx.getSource().sendFeedback(() -> Text.literal(
                                                "§a已生成魂兽：" + beast.getCustomName().getString()
                                                        + " §7(" + String.format(Locale.ROOT, "%.1f, %.1f, %.1f", pos.x, pos.y, pos.z) + ")"), false);
                                        return 1;
                                    })
                                    // v28：可选指定这只魂兽的年份，例如 /douluo_beast spawn man_face_spider 2260
                                    .then(CommandManager.argument("year", IntegerArgumentType.integer(1, 999999))
                                            .executes(ctx -> {
                                                String key = StringArgumentType.getString(ctx, "species").toLowerCase(Locale.ROOT);
                                                if (!MODEL_CMD.containsKey(key)) {
                                                    ctx.getSource().sendError(Text.literal("未知魂兽：" + key));
                                                    return 0;
                                                }
                                                int year = IntegerArgumentType.getInteger(ctx, "year");
                                                Vec3d pos = ctx.getSource().getPosition();
                                                MobEntity beast = spawnAt(ctx.getSource().getWorld(), key,
                                                        pos.x, pos.y, pos.z, true, ctx.getSource().getWorld().getRandom(), year);
                                                if (beast == null) {
                                                    ctx.getSource().sendError(Text.literal("此处无法生成魂兽"));
                                                    return 0;
                                                }
                                                ctx.getSource().sendFeedback(() -> Text.literal(
                                                        "§a已生成魂兽：" + beast.getCustomName().getString()
                                                                + " §7(" + String.format(Locale.ROOT, "%.1f, %.1f, %.1f", pos.x, pos.y, pos.z) + ")"), false);
                                                return 1;
                                            }))))
                    .then(CommandManager.literal("core")
                            .then(CommandManager.argument("x", com.mojang.brigadier.arguments.IntegerArgumentType.integer())
                                    .then(CommandManager.argument("z", com.mojang.brigadier.arguments.IntegerArgumentType.integer())
                                            .executes(ctx -> {
                                                int cx = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "x");
                                                int cz = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "z");
                                                ZoneKind zk = forestLayer(ForestRegion.XINGDOU, cx, cz);
                                                ctx.getSource().sendFeedback(() -> Text.literal(
                                                        "§b星斗大森林分层判定(" + cx + "," + cz + ")：§e" + zk.name()
                                                                + " §7（仅用于分层规则核验；实际还需位于对应森林群系）"), false);
                                                return 1;
                                            }))))
                    .then(CommandManager.literal("zone").executes(ctx -> {
                        ServerWorld zw = ctx.getSource().getWorld();
                        BlockPos zp = BlockPos.ofFloored(ctx.getSource().getPosition());
                        ZoneKind zk = zoneOf(zw, zp);
                        String biomeId = biomePath(zw, zp);
                        ForestRegion fr = forestRegionAt(zw, zp);
                        ctx.getSource().sendFeedback(() -> Text.literal(
                                "§b魂兽生态分区：§e" + zk.name() + (fr != null ? " §7[" + fr.cn + "]" : "")
                                        + " §7[群系 " + biomeId + "]"
                                        + "（外层=百年、中层=千年、核心=万年以上；WILD 千年封顶；NONE 不生成）"), false);
                        return 1;
                    }))
                    .then(CommandManager.literal("list").executes(ctx -> {
                        StringBuilder sb = new StringBuilder("§6魂兽图鉴：§7（★=森林专属，野外不会生成）");
                        for (String s : SPECIES) {
                            boolean forestOnly = true;
                            for (String w : WILD_SPECIES) {
                                if (w.equals(s)) {
                                    forestOnly = false;
                                    break;
                                }
                            }
                            sb.append("\n§7- ").append(DISPLAY_NAME.get(s)).append(forestOnly ? " §2★森林专属" : " §8野外常见")
                                    .append(" §8[年份 ").append(RingMeta.yearMinOf(RingMeta.speciesIdForKey(s)))
                                    .append("~").append(RingMeta.yearMaxOf(RingMeta.speciesIdForKey(s))).append("年]")
                                    .append(HOSTILE_KEYS.contains(s) ? " §c[敌对]" : " §a[中立]")
                                    .append(" §8[碰撞箱 ").append(CARRIER_DESC.get(s)).append("]");
                        }
                        ctx.getSource().sendFeedback(() -> Text.literal(sb.toString()), false);
                        return 1;
                    }))
                    .then(CommandManager.literal("clear").executes(ctx -> {
                        int n = clearBeasts(ctx.getSource().getWorld());
                        int finalN = n;
                        ctx.getSource().sendFeedback(() -> Text.literal("§e已清除 " + finalN + " 只魂兽"), false);
                        return n;
                    }))
            );
        });
    }

    private static final SuggestionProvider<net.minecraft.server.command.ServerCommandSource> SUGGESTIONS = (ctx, builder) -> {
        for (String s : SPECIES) {
            if (s.startsWith(builder.getRemainingLowerCase())) {
                builder.suggest(s);
            }
        }
        return builder.buildFuture();
    };

    private static int clearBeasts(ServerWorld world) {
        List<Entity> list = new ArrayList<>();
        for (Entity e : world.iterateEntities()) {
            if (e.getCommandTags().contains("dl_soulbeast") || e.getCommandTags().contains("dl_soulbeast_model")) {
                list.add(e);
            }
        }
        for (Entity e : list) {
            if (e instanceof MobEntity mob) {
                for (Entity p : new ArrayList<>(mob.getPassengerList())) {
                    detachPassenger(p);
                }
            }
            e.discard();
        }
        return list.size();
    }

    // ================================================================== 群系判定
    private static String biomePath(ServerWorld world, BlockPos pos) {
        Optional<RegistryKey<Biome>> key = world.getBiome(pos).getKey();
        if (key.isEmpty()) return "";
        Identifier id = key.get().getValue();
        return id.getNamespace() + ":" + id.getPath();
    }

    private static final double FOREST_EXPAND = Math.sqrt(1.5);

    /**
     * 三大森林扩大为原先 1.5 倍面积（线性 ×√1.5）后的外椭圆参数：
     * {cx, cz, rx, rz, 核心层分界(占半径比例), 中层分界(占半径比例)}。
     * 星斗 (1820,418) / 猎魂 (-1252,-232) / 落日 (-520,-1680) / 皇家狩猎场 (1120,-1130)。
     * 分层按归一化椭圆半径 s=sqrt(dx²/rx²+dz²/rz²)：s≤核心分界=核心万年，≤中部分界=千年，其余=外层百年。
     */
    private static final double[][] FOREST_ELLIPSES = {
            {1820.0, 418.0, 1366.0 * FOREST_EXPAND, 744.0 * FOREST_EXPAND, 0.34, 0.67},  // 星斗大森林
            {-1252.0, -232.0, 484.0 * FOREST_EXPAND, 302.0 * FOREST_EXPAND, 0.34, 0.67}, // 猎魂森林
            {-520.0, -1680.0, 854.0 * FOREST_EXPAND, 488.0 * FOREST_EXPAND, 0.34, 0.67}, // 落日森林
            {1120.0, -1130.0, 160.0, 160.0, 0.45, 0.75}                                  // 皇家狩猎场（非三大森林，保持独立）
    };

    private static ForestRegion forestRegionOfPath(String path) {
        if (path.equals("xingdou_forest") || path.equals("xingdou_lake")) return ForestRegion.XINGDOU;
        if (path.equals("hunt_soul_forest")) return ForestRegion.HUNT;
        if (path.equals("luori_forest") || path.equals("binghuo")) return ForestRegion.LUORI;
        if (path.equals("royal_hunt")) return ForestRegion.ROYAL;
        return null;
    }

    /** 从方块所在群系读取所属森林区域；不是森林返回 null。 */
    private static ForestRegion forestRegionAt(ServerWorld world, BlockPos pos) {
        String biome = biomePath(world, pos);
        int colon = biome.indexOf(':');
        if (colon <= 0 || !"douluo".equals(biome.substring(0, colon))) return null;
        return forestRegionOfPath(biome.substring(colon + 1));
    }

    /** 按扩大后的椭圆把森林内坐标分为外层/中层/核心三层（越界按外层处理）。 */
    private static ZoneKind forestLayer(ForestRegion region, int x, int z) {
        double[] e = FOREST_ELLIPSES[region.ordinal()];
        double dx = (x - e[0]) / e[2];
        double dz = (z - e[1]) / e[3];
        double s = Math.sqrt(dx * dx + dz * dz);
        if (s <= e[4]) return ZoneKind.FOREST_CORE;
        if (s <= e[5]) return ZoneKind.FOREST_MIDDLE;
        return ZoneKind.FOREST_OUTER;
    }

    private static boolean isForestZone(ZoneKind z) {
        return z == ZoneKind.FOREST_OUTER || z == ZoneKind.FOREST_MIDDLE || z == ZoneKind.FOREST_CORE;
    }

    private static ZoneKind zoneAtBiomePath(String path, int x, int z) {
        ForestRegion fr = forestRegionOfPath(path);
        if (fr != null) return forestLayer(fr, x, z);
        return null;
    }

    private static ZoneKind zoneOf(ServerWorld world, BlockPos pos) {
        if (!world.getRegistryKey().equals(World.OVERWORLD)) {
            return ZoneKind.NONE;
        }
        String biome = biomePath(world, pos);
        if (biome.isEmpty()) return ZoneKind.NONE;
        int colon = biome.indexOf(':');
        if (colon <= 0) return ZoneKind.NONE;
        String ns = biome.substring(0, colon);
        String path = biome.substring(colon + 1);
        if ("douluo".equals(ns)) {
            // 星斗大森林（含中心湖）、猎魂森林、落日森林（含冰火两仪眼）、皇家狩猎场的三层生态
            ZoneKind fz = zoneAtBiomePath(path, pos.getX(), pos.getZ());
            if (fz != null) return fz;
            // 极北之地（jibei）与所有城池/学院/宫殿等 douluo 群系：v22 起不再生成魂兽
            return ZoneKind.NONE;
        }
        if (!"minecraft".equals(ns)) {
            return ZoneKind.NONE;
        }
        // 原版野外：排除海洋/河流/沙滩等水域
        if (path.contains("ocean") || path.contains("river") || path.contains("beach")
                || path.equals("deep_dark") || path.equals("mushroom_fields")
                || path.equals("the_void") || path.equals("stony_shore")) {
            return ZoneKind.NONE;
        }
        // v22：冰雪/针叶林等原版群系统一按野外处理（不再有独立的极北魂兽区）
        return ZoneKind.WILD;
    }

    private static ZoneConfig configFor(ZoneKind zone) {
        return switch (zone) {
            case FOREST_CORE -> FOREST_CORE_CFG;
            case FOREST_MIDDLE -> FOREST_MIDDLE_CFG;
            case FOREST_OUTER -> FOREST_OUTER_CFG;
            default -> WILD_CFG;
        };
    }

    /** 是否允许魂兽出没的自然地带（仅主世界原版野外 + 星斗/猎魂/落日/皇家狩猎场等森林；极北之地与各城池不生成）。 */
    public static boolean isSoulBeastZone(ServerWorld world, BlockPos pos) {
        return zoneOf(world, pos) != ZoneKind.NONE;
    }

    /** v36 调试/探针辅助：返回某坐标的魂兽生态分区名（NONE/WILD/FOREST_OUTER/FOREST_CORE）。 */
    public static String zoneDebugName(ServerWorld world, BlockPos pos) {
        return zoneOf(world, pos).name();
    }

    /**
     * SpawnHelper Mixin 调用：v26 起主世界完全取消原版生物自然生成（任何群系都不再刷原版怪/原版动物），
     * 全世界的生物由魂兽生态接管；下界与末地保持原样，不影响烈焰棒等特有物资。
     */
    public static boolean shouldSuppressVanillaSpawns(ServerWorld world, WorldChunk chunk) {
        return world.getRegistryKey().equals(World.OVERWORLD);
    }

    // ================================================================== v26 中立 / 敌对与激怒
    private static String speciesKeyOf(Entity e) {
        for (String tag : e.getCommandTags()) {
            if (tag.startsWith("dl_beast_key_")) {
                return tag.substring("dl_beast_key_".length());
            }
        }
        return null;
    }

    /** 该物种是否为天然敌对魂兽（主动攻击玩家）。 */
    public static boolean isHostileSpecies(Entity e) {
        String key = speciesKeyOf(e);
        return key != null && HOSTILE_KEYS.contains(key);
    }

    /** 玩家打中魂兽时调用：中立魂兽被激怒 30 秒（期间会反击附近玩家）。 */
    public static void provoke(Entity mob) {
        if (mob == null) return;
        PROVOKED_UNTIL.put(mob.getUuid(), System.currentTimeMillis() + PROVOKE_MS);
        // v1.3.4 修订：中立魂兽平时 AI 关闭站桩；一旦被攻击立刻恢复 AI 进行反击。
        if (mob instanceof MobEntity me) {
            try {
                me.setAiDisabled(false);
            } catch (Throwable ignored) {
            }
        }
    }

    public static boolean isProvoked(Entity mob) {
        Long until = PROVOKED_UNTIL.get(mob.getUuid());
        if (until == null) return false;
        if (System.currentTimeMillis() > until) {
            PROVOKED_UNTIL.remove(mob.getUuid());
            return false;
        }
        return true;
    }

    /**
     * MobEntity.setTarget 拦截：中立魂兽在未被激怒时拒绝锁定任何目标；
     * 天然敌对魂兽、Boss 以及非魂兽实体一律放行。
     */
    public static boolean isTargetAllowed(MobEntity mob, Entity target) {
        if (target == null) return true;
        if (ElementSystem.distracted(mob,target)) return false;
        if (!mob.getCommandTags().contains("dl_soulbeast")) return true;
        if (isHostileSpecies(mob)) return true;
        return isProvoked(mob);
    }

    /**
     * 魂兽 / Boss 死亡：按「这只魂兽自己的年份」把击杀修为发给玩家、并把它掉落的魂环写成「该年份 + 来源兽种」（v28）。
     * 例：128 年的百年人面魔蛛 → 掉 128 年百年魂环；2260 年的千年人面魔蛛 → 掉 2260 年千年魂环。
     * v1.3.0：击杀魂兽 / Boss 不再掉落原版经验球，改为直接发放魂师修为（dl_exp）——魂兽 = 年份×0.01（封顶 500），
     * Boss = 1000~5000 按挑战难度梯度划分。
     */
    public static void onDeath(net.minecraft.entity.LivingEntity entity, net.minecraft.entity.damage.DamageSource source) {
        try {
            if (!(entity instanceof MobEntity mob)) return;
            if (!(mob.getWorld() instanceof ServerWorld sw)) return;
            ServerPlayerEntity killer = null;
            try {
                if (source != null) {
                    if (source.getAttacker() instanceof ServerPlayerEntity kp) killer = kp;
                    else if (source.getSource() instanceof ServerPlayerEntity kp2) killer = kp2;
                }
            } catch (Throwable ignored) {
            }
            boolean beast = mob.getCommandTags().contains("dl_soulbeast");
            boolean boss = !beast && mob.getCommandTags().contains("dl_boss");
            if (!beast && !boss) return;
            if (beast) {
                int sp = RingMeta.speciesIdForKey(speciesKeyOf(mob));
                if (sp <= 0) return;
                // v28：年份取自这只魂兽个体本身（旧存档没补过年份的才现补一个并存回实体）
                int year = beastYearOf(mob);
                if (year <= 0) {
                    year = RingMeta.rollBeastYear(sw.random, sp);
                    mob.addCommandTag("dl_beast_year" + year);
                }
                // v1.3.0：击杀魂兽 → 魂师修为 = 年份 × 0.01（四舍五入，最低 1，封顶 500）
                int cultivation = Math.max(1, Math.min(500, (int) Math.round(year * 0.01)));
                awardCultivation(sw, mob, true, source, cultivation);
                finalizeRingDrops(sw, mob, sp, year, killer);
            } else {
                // Boss 掉落的十万年魂环：来源 = Boss 对应魂兽种（影响魂环属性），年份 100000~130000
                int sp = 0;
                String bossKey = null;
                for (String t : mob.getCommandTags()) {
                    if (t.startsWith("dl_boss_")) {
                        String k = t.substring("dl_boss_".length());
                        if (bossKey == null) bossKey = k;
                        int id = RingMeta.speciesIdForKey(k);
                        if (id >= 17) {
                            sp = id;
                        }
                    }
                }
                // v1.3.0：Boss → 同维度 80 格内的参战玩家各自获得修为（1000~5000）
                if (bossKey != null) {
                    awardCultivation(sw, mob, false, source, BOSS_CULTIVATION.getOrDefault(bossKey, 0));
                }
                if (sp > 0) finalizeRingDrops(sw, mob, sp, RingMeta.rollBeastYear(sw.random, sp), killer);
            }
        } catch (Throwable ignored) {
        }
    }

    /**
     * v1.3.0：发放魂师修为。魂兽只发给击杀者玩家；Boss 发给同维度 80 格内所有玩家（与 reward_* 发放规则一致）。
     * 通过命令调用数据包函数 train/gain_award：把数值写入 #gain_award dl_tmp 后执行，由数据包完成加修为、升级链与提示。
     */
    private static void awardCultivation(ServerWorld sw, net.minecraft.entity.LivingEntity dead, boolean beast,
                                         net.minecraft.entity.damage.DamageSource source, int amount) {
        if (amount <= 0) return;
        MinecraftServer server = sw.getServer();
        if (server == null) return;
        List<ServerPlayerEntity> receivers = new ArrayList<>();
        if (beast) {
            ServerPlayerEntity killer = null;
            if (source != null) {
                if (source.getAttacker() instanceof ServerPlayerEntity p) killer = p;
                else if (source.getSource() instanceof ServerPlayerEntity p2) killer = p2;
            }
            if (killer != null && !killer.isSpectator()) receivers.add(killer);
        } else {
            Box box = dead.getBoundingBox().expand(80.0, 80.0, 80.0);
            for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
                if (p.getWorld() == sw && p.getBoundingBox().intersects(box) && p.isAlive() && !p.isSpectator()
                        && (!ArenaAtlas.isArena(sw) || ArenaParty.current(p))) receivers.add(p);
            }
        }
        for (ServerPlayerEntity p : receivers) {
            try {
                server.getCommandManager().executeWithPrefix(server.getCommandSource(),
                        "scoreboard players set #gain_award dl_tmp " + amount);
                server.getCommandManager().executeWithPrefix(server.getCommandSource(),
                        "execute as " + p.getName().getString() + " run function douluo:gameplay/train/gain_award");
            } catch (Throwable ignored) {
            }
        }
    }

    /**
     * v1.3.4 魂环悬浮掉落：魂兽/Boss 死亡掉落的雪球魂环不再作为普通掉落物留在地上，
     * 而是立即转换为「悬浮一格高、旋转、按年份配色」的魂环（靠近按拾取键或右键收存）。
     * 原版掉落物实体被移除；击杀者获得 60 秒优先拾取权。
     */
    private static void finalizeRingDrops(ServerWorld sw, net.minecraft.entity.LivingEntity dead, int sp, int year,
                                          ServerPlayerEntity killer) {
        // All bundled loot tables contain at most one ring. Match only a fresh
        // drop from this creature, not stored rings or an unrelated neighbour.
        var nearby=sw.getEntitiesByClass(net.minecraft.entity.ItemEntity.class,dead.getBoundingBox().expand(1.1,1.8,1.1),
                it->it.age<=1 && it.getStack().isOf(net.minecraft.item.Items.SNOWBALL));
        nearby.sort(java.util.Comparator.comparingDouble(ie->ie.squaredDistanceTo(dead)));
        for(var ie:nearby){
            ItemStack st=ie.getStack();
            NbtCompound n=st.getNbt();
            if(n==null || n.contains("dl_year") && sp<17)continue;
            int cmd=n.getInt("CustomModelData");
            if(cmd<2101 || cmd>2105 || !n.contains("dl_loot_source"))continue;
            if(RingMeta.speciesIdForKey(n.getString("dl_loot_source"))!=sp)continue;
            if(sp>=17 && n.getInt("dl_sp")==sp && n.getInt("dl_year")>0)year=n.getInt("dl_year");
            if(RingDropManager.spawnAt(sw,dead.getPos(),year,sp,cmd-2100,killer)){
                if(st.getCount()==1)ie.discard();
                else{ItemStack rest=st.copy();rest.decrement(1);ie.setStack(rest);}
            }else{
                ItemStack copy=st.copy();
                RingMeta.writeRingItem(copy,year,sp);
                ie.setStack(copy);
            }
            return;
        }
    }

    // ================================================================== 生成
    private static NbtCompound itemDisplayNbt(String key, int cmd, double scale, double passengerY) {
        double rawYMin = RAW_YMIN.get(key);
        // 模型最低点对齐载体脚底：ItemDisplay 位于载体挂点(passengerY)，模型中心再按包围盒最低点补偿
        double ty = (8.0 - rawYMin) / 16.0 * scale - passengerY;
        NbtCompound root = new NbtCompound();
        NbtCompound item = new NbtCompound();
        item.putString("id", "minecraft:amethyst_shard");
        item.putByte("Count", (byte) 1);
        NbtCompound tag = new NbtCompound();
        tag.putInt("CustomModelData", cmd);
        item.put("tag", tag);
        root.put("item", item);
        NbtCompound trans = new NbtCompound();
        trans.put("translation", floatList(0.0f, (float) ty, 0.0f));
        trans.put("left_rotation", floatList(0f, 0f, 0f, 1f));
        trans.put("right_rotation", floatList(0f, 0f, 0f, 1f));
        trans.put("scale", floatList((float) scale, (float) scale, (float) scale));
        root.put("transformation", trans);
        root.putFloat("view_range", 4.5f);
        root.putInt("brightness", 15728880);
        return root;
    }

    private static NbtList floatList(float a, float b, float c) {
        NbtList list = new NbtList();
        list.add(NbtFloat.of(a));
        list.add(NbtFloat.of(b));
        list.add(NbtFloat.of(c));
        return list;
    }

    private static NbtList floatList(float a, float b, float c, float d) {
        NbtList list = new NbtList();
        list.add(NbtFloat.of(a));
        list.add(NbtFloat.of(b));
        list.add(NbtFloat.of(c));
        list.add(NbtFloat.of(d));
        return list;
    }

    public static MobEntity spawnAt(ServerWorld world, String key, double x, double y, double z,
                                    boolean persistent, net.minecraft.util.math.random.Random random) {
        return spawnAt(world, key, x, y, z, persistent, random, 0);
    }

    /**
     * v28：spawnAt 带个体年份——forcedYear > 0 时用指定年份（命令 / 测试），否则在物种年份区间内随机一个。
     * 年份在「出生」这一刻就确定并写入实体标签（dl_beast_year&lt;年份&gt; / dl_beast_agetier&lt;档位&gt;），
     * 名条同步显示年份与档位；血量、攻击、击杀经验、掉落魂环的年份与档位全部跟着这只魂兽走。
     */
    public static MobEntity spawnAt(ServerWorld world, String key, double x, double y, double z,
                                    boolean persistent, net.minecraft.util.math.random.Random random, int forcedYear) {
        Integer cmd = MODEL_CMD.get(key);
        if (cmd == null) return null;
        Integer speciesTier = TIER.get(key);
        if (speciesTier == null) return null;
        int tier = speciesTier;
        double scale = SCALE.get(key);
        EntityType<? extends MobEntity> carrierType = CARRIER.get(key);
        if (carrierType == null) return null;
        MobEntity carrier = carrierType.create(world);
        if (carrier == null) return null;
        carrier.refreshPositionAndAngles(x, y, z, random.nextFloat() * 360f - 180f, 0f);
        // 载体只负责碰撞箱、AI 与承伤，本体完全隐形，画面只显示 S 级 3D 精模
        carrier.setInvisible(true);
        carrier.setCanPickUpLoot(false);
        // 永久火焰抗性（防止僵尸类载体白天自燃）与无限隐身（1.20.1 普通生物 Invisible NBT 不持久化）
        carrier.addStatusEffect(new StatusEffectInstance(StatusEffects.FIRE_RESISTANCE, Integer.MAX_VALUE, 0, false, false));
        carrier.addStatusEffect(new StatusEffectInstance(StatusEffects.INVISIBILITY, Integer.MAX_VALUE, 0, false, false));
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            carrier.equipStack(slot, ItemStack.EMPTY);
        }
        if (persistent) {
            carrier.setPersistent();
            carrier.addCommandTag("dl_soulbeast_summoned");
        }
        carrier.addCommandTag("dl_soulbeast");
        carrier.addCommandTag("dl_beast_key_" + key);
        carrier.addCommandTag("dl_beast_tier" + tier);
        // v1.3.4 修订：中立魂兽未激怒时关闭 AI（原版寻路在水域/密林里持续重算，是森林服务端 tick 与
        // 实体位置同步的主要开销）；被玩家打中时 provoke() 会立刻重新启用 AI 反击，30 秒后自动恢复站桩。
        if (!HOSTILE_KEYS.contains(key)) {
            carrier.setAiDisabled(true);
        }
        // v28：出生即确定这只魂兽自己的年份，并按年份档位设置名条、血量、攻击
        int sp = RingMeta.speciesIdForKey(key);
        int year = forcedYear > 0 ? forcedYear : RingMeta.rollBeastYear(random, sp);
        applyBeastAge(carrier, key, year, true);
        if (carrier.getAttributeInstance(EntityAttributes.GENERIC_FOLLOW_RANGE) != null) {
            carrier.getAttributeInstance(EntityAttributes.GENERIC_FOLLOW_RANGE).setBaseValue(32.0);
        }
        if (carrier.getAttributeInstance(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE) != null) {
            carrier.getAttributeInstance(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE).setBaseValue(0.04 + tier * 0.02);
        }
        // 战利品表（魂环掉落 + v26 原版替代掉落）：每只魂兽按物种独立掉落表
        NbtCompound lootNbt = new NbtCompound();
        lootNbt.putString("DeathLootTable", "douluo:entities/beast_" + key);
        lootNbt.putLong("DeathLootTableSeed", random.nextLong());
        carrier.readNbt(lootNbt);
        float yaw = carrier.getYaw();
        carrier.refreshPositionAndAngles(x, y, z, yaw, 0f);
        carrier.setHeadYaw(yaw);
        carrier.setBodyYaw(yaw);
        if (!world.spawnEntity(carrier)) {
            return null;
        }
        attachModel(world, carrier, key, cmd, scale);
        return carrier;
    }

    private static void attachModel(ServerWorld world, MobEntity carrier, String key, int cmd, double scale) {
        DisplayEntity.ItemDisplayEntity display = EntityType.ITEM_DISPLAY.create(world);
        if (display == null) return;
        // 乘客骑乘挂点：多数生物为 高度 * 0.75；模型最低点补偿到载体脚底
        double passengerY = carrier.getHeight() * 0.75;
        display.readNbt(itemDisplayNbt(key, cmd, scale, passengerY));
        display.setNoGravity(true);
        display.setInvulnerable(true);
        display.refreshPositionAndAngles(carrier.getX(), carrier.getY(), carrier.getZ(), carrier.getYaw(), 0f);
        display.addCommandTag("dl_soulbeast_model");
        display.setYaw(carrier.getYaw());
        if (world.spawnEntity(display)) {
            display.startRiding(carrier, true);
        } else {
            display.discard();
        }
    }

    // ================================================================== 原版生物清理
    private static void purgeVanillaMobs(ServerWorld world, ServerPlayerEntity around) {
        // v26：主世界全境清除原版生物（不再只限魂兽生态区）；玩家周围 100×56×100 空间检索
        net.minecraft.util.math.Box box = around.getBoundingBox().expand(100.0, 56.0, 100.0);
        List<MobEntity> list = world.getEntitiesByClass(MobEntity.class, box,
                SoulBeastManager::isPurgeableVanillaMob);
        for (MobEntity mob : list) {
            for (Entity p : new ArrayList<>(mob.getPassengerList())) {
                detachPassenger(p);
            }
            mob.discard();
        }
    }

    private static void detachPassenger(Entity passenger) {
        // The model belongs to this carrier. A rider does not.
        if (passenger instanceof DisplayEntity && passenger.getCommandTags().contains("dl_soulbeast_model")) {
            passenger.discard();
        } else {
            passenger.stopRiding();
        }
    }

    private static boolean isPurgeableVanillaMob(MobEntity mob) {
        if (mob.hasPassengers() || mob.hasVehicle() || mob.isLeashed() || mob.isPersistent()) return false;
        if (mob.getAttacker() instanceof ServerPlayerEntity && mob.age - mob.getLastAttackedTime() <= 200) return false;
        // 所有 douluo 自己的实体（魂兽、Boss、NPC 等）均带 dl_ 标签，一律保留
        for (String tag : mob.getCommandTags()) {
            if (tag.startsWith("dl_")) return false;
        }
        if (mob.hasCustomName()) return false;
        if (mob instanceof VillagerEntity || mob instanceof WanderingTraderEntity
                || mob instanceof IronGolemEntity || mob instanceof SnowGolemEntity) {
            return false;
        }
        // v26：凋灵 / 末影龙属于玩家主动召唤的 Boss，保留
        if (mob instanceof net.minecraft.entity.boss.WitherEntity
                || mob instanceof net.minecraft.entity.boss.dragon.EnderDragonEntity) {
            return false;
        }
        if (mob instanceof TameableEntity tame && tame.isTamed()) return false;
        if (mob instanceof AbstractHorseEntity horse && horse.isTame()) return false;
        Identifier id = Registries.ENTITY_TYPE.getId(mob.getType());
        return id != null && "minecraft".equals(id.getNamespace());
    }

    // ================================================================== 每 tick 维护
    public static void tick(MinecraftServer server) {
        int tick = server.getTicks();
        ServerWorld overworld = server.getOverworld();
        if (overworld == null) return;

        // v16：和平难度会立刻清除全部 Monster 类魂兽/Boss 载体（Zoglin/Spider/Husk/Ravager/MagmaCube 等）。
        // 魂兽生态运行期间始终兜底维持普通难度；玩家即使手动切回和平，下一 tick 也会自动恢复普通。
        if (overworld.getDifficulty() == Difficulty.PEACEFUL) {
            server.setDifficulty(Difficulty.NORMAL, true);
        }
        // v26：定期清理已过期的“激怒”记录，避免 UUID 表无限增长
        if (tick % 200 == 0) {
            long nowMs = System.currentTimeMillis();
            PROVOKED_UNTIL.entrySet().removeIf(en -> en.getValue() == null || nowMs > en.getValue());
        }

        // v1.3.4 修订：8 tick 一次维护（原 4 tick）已足够同步隐身/火抗/模型朝向，减半实体扫描频率
        if (tick % 8 == 0) {
            List<ServerPlayerEntity> aroundPlayers = overworld.getPlayers();
            if (!aroundPlayers.isEmpty()) {
                Set<UUID> seenBeasts = new HashSet<>();
                for (ServerPlayerEntity aroundPlayer : aroundPlayers) {
                    Box area = aroundPlayer.getBoundingBox().expand(96.0, 48.0, 96.0);
                    List<MobEntity> nearBeasts = overworld.getEntitiesByClass(MobEntity.class, area,
                            m -> m.getCommandTags().contains("dl_soulbeast"));
                    for (MobEntity mob : nearBeasts) {
                        if (!seenBeasts.add(mob.getUuid())) continue;
                        if (!mob.isAlive()) continue;
                        Set<String> tags = mob.getCommandTags();
                        String key = null;
                        for (String tag : tags) {
                            if (tag.startsWith("dl_beast_key_")) {
                                key = tag.substring("dl_beast_key_".length());
                                break;
                            }
                        }
                        if (key == null) continue;
                        // v28：旧存档里已存在的魂兽没有年份标签 → 加载时补一个个体年份，并刷新名条 / 强度（保持血量比例）
                        if (beastYearOf(mob) <= 0) {
                            int yr = RingMeta.rollBeastYear(overworld.getRandom(), RingMeta.speciesIdForKey(key));
                            if (yr > 0) applyBeastAge(mob, key, yr, false);
                        }
                        mob.setInvisible(true);
                        if (!mob.hasStatusEffect(StatusEffects.INVISIBILITY)) {
                            mob.addStatusEffect(new StatusEffectInstance(StatusEffects.INVISIBILITY, Integer.MAX_VALUE, 0, false, false));
                        }
                        if (!mob.hasStatusEffect(StatusEffects.FIRE_RESISTANCE)) {
                            mob.addStatusEffect(new StatusEffectInstance(StatusEffects.FIRE_RESISTANCE, Integer.MAX_VALUE, 0, false, false));
                        }
                        // v25：发光（Glowing）会让隐形的魂兽载体渲染出一圈原版生物的白色轮廓（即玩家看到的“透明模型”），持续清除
                        if (mob.hasStatusEffect(StatusEffects.GLOWING)) {
                            mob.removeStatusEffect(StatusEffects.GLOWING);
                        }
                        // v26：中立魂兽（未被激怒）不主动攻击玩家——清掉 AI 兜底误锁的目标；天然敌对种保持原样
                        if (!HOSTILE_KEYS.contains(key) && mob.getTarget() != null && !isProvoked(mob)) {
                            mob.setTarget(null);
                        }
                        // v1.3.4 修订：中立魂兽未激怒时保持 AI 关闭（站桩），激怒期间恢复 AI，过期后重新站桩；
                        // 天然敌对种与正在反击的中立种不受影响。旧存档里 AI 仍开着的魂兽也会在这里被收敛。
                        boolean wantIdle = !HOSTILE_KEYS.contains(key) && !isProvoked(mob) && mob.getTarget() == null;
                        if (mob.isAiDisabled() != wantIdle) {
                            mob.setAiDisabled(wantIdle);
                        }
                        DisplayEntity display = null;
                        for (Entity p : mob.getPassengerList()) {
                            if (p instanceof DisplayEntity d && d.getCommandTags().contains("dl_soulbeast_model")) {
                                display = d;
                                break;
                            }
                        }
                        if (display == null) {
                            Integer cmd = MODEL_CMD.get(key);
                            if (cmd != null) attachModel(overworld, mob, key, cmd, SCALE.get(key));
                        } else {
                            float yaw = mob.getYaw();
                            if (Math.abs(MathHelper.wrapDegrees(display.getYaw() - yaw)) > 2.0f) {
                                display.setYaw(yaw);
                            }
                            display.setPitch(0.0f);
                        }
                    }
                }
            }
        }

        // 每 40 tick（v26 性能：三次全维度遍历合并为一次；v1303 限制在玩家周围 160 格内检索，避免扫描全主世界）
        //   (a) 清理失去载体的魂兽模型；(b) 清理远离所有玩家的自然魂兽（召唤/命名的常驻，防止堆积卡顿）
        // v1304 性能：40 tick → 100 tick，降低大半径全实体检索频率
        if (tick % 100 == 0) {
            List<ServerPlayerEntity> players = overworld.getPlayers();
            List<Entity> toDiscard = null;
            Set<UUID> seenCleanup = new HashSet<>();
            for (ServerPlayerEntity pl : players) {
                Box cleanupArea = pl.getBoundingBox().expand(160.0, 64.0, 160.0);
                List<Entity> candidates = overworld.getEntitiesByClass(Entity.class, cleanupArea,
                        e -> e.getCommandTags().contains("dl_soulbeast_model") || e.getCommandTags().contains("dl_soulbeast"));
                for (Entity e : candidates) {
                    if (!seenCleanup.add(e.getUuid())) continue;
                    if (e.getCommandTags().contains("dl_soulbeast_model")) {
                        Entity vehicle = e.getVehicle();
                        if (vehicle == null || vehicle.isRemoved() || !vehicle.isAlive()
                                || !vehicle.getCommandTags().contains("dl_soulbeast")) {
                            if (toDiscard == null) toDiscard = new ArrayList<>();
                            toDiscard.add(e);
                        }
                        continue;
                    }
                    if (e instanceof MobEntity mob && mob.getCommandTags().contains("dl_soulbeast")
                            && !mob.getCommandTags().contains("dl_soulbeast_summoned")) {
                        boolean near = false;
                        for (ServerPlayerEntity p : players) {
                            if (p.squaredDistanceTo(mob) <= 128.0 * 128.0) {
                                near = true;
                                break;
                            }
                        }
                        if (!near) {
                            if (toDiscard == null) toDiscard = new ArrayList<>();
                            toDiscard.add(mob);
                        }
                    }
                }
            }
            if (toDiscard != null) {
                for (Entity e : toDiscard) {
                    if (e instanceof MobEntity mob) {
                        for (Entity p : new ArrayList<>(mob.getPassengerList())) detachPassenger(p);
                    }
                    e.discard();
                }
            }
        }

        // v1304 性能：100 tick → 200 tick，降低大范围清扫频率
        if (tick % 200 == 0) {
            for (ServerPlayerEntity player : overworld.getPlayers()) {
                if (!player.isSpectator()) {
                    purgeVanillaMobs(overworld, player);
                }
            }
        }

        // v1.3.1：每 5 tick 只做分组；B 区域共享配额——三大森林按「区域+层」共享上限，
        // 7 分钟渐进补满（每 interval=420s/cap 补 1 只），进区仅小首刷 ceil(cap/3)，不再按玩家无限叠刷。
        if (tick % 5 == 0) {
            long now = System.currentTimeMillis();
            Map<String, ForestGroup> forestGroups = new HashMap<>();
            for (ServerPlayerEntity player : overworld.getPlayers()) {
                if (player.isSpectator()) continue;
                UUID_KEY uk = new UUID_KEY(player.getUuid());
                Vec3d pos = player.getPos();
                Vec3d lastPos = LAST_POS.put(uk, pos);
                boolean teleported = lastPos != null && lastPos.squaredDistanceTo(pos) > 128.0 * 128.0;
                ZoneKind zone = zoneOf(overworld, player.getBlockPos());
                ForestRegion region = forestRegionAt(overworld, player.getBlockPos());
                String zoneKey = region != null ? region.name() + ":" + zone.name() : zone.name();
                String prevKey = LAST_ZONE.put(uk, zoneKey);
                boolean entered = teleported || !zoneKey.equals(prevKey);

                if (region == null || !isForestZone(zone)) {
                    // Keep a real 105s cooldown. Clearing it on every pass used
                    // to trigger a 96-block query and up to 30 probes every 250ms.
                    if(zone!=ZoneKind.WILD)LAST_SPAWN_MS.remove(uk);
                    // 主世界野外：每名玩家独立上限 4（原 12 的 1/3），进区小首刷 2，之后每 105 秒渐进补 1 只
                    if (zone == ZoneKind.WILD) {
                        if (entered) {
                            LAST_SPAWN_MS.put(uk, now);
                            int nearby = countNearbyBeasts(overworld, player, 96.0);
                            int burst = Math.max(0, Math.min(WILD_CFG.burst, WILD_CFG.cap - nearby));
                            if (burst > 0) {
                                tryNaturalSpawn(overworld, player, burst, 8.0, 32.0, 48, ZoneKind.WILD, null);
                            }
                        } else {
                            long last = LAST_SPAWN_MS.getOrDefault(uk, 0L);
                            if (now - last < WILD_CFG.intervalMs) continue;
                            LAST_SPAWN_MS.put(uk, now);
                            int nearby = countNearbyBeasts(overworld, player, 96.0);
                            if (nearby >= WILD_CFG.cap) continue;
                            tryNaturalSpawn(overworld, player, 1, WILD_CFG.minDist, WILD_CFG.maxDist,
                                    WILD_CFG.attempts, ZoneKind.WILD, null);
                        }
                    }
                    continue;
                }

                String gkey = region.name() + ":" + zone.name();
                ForestGroup group = forestGroups.get(gkey);
                if (group == null) {
                    group = new ForestGroup(region, zone);
                    forestGroups.put(gkey, group);
                }
                group.players.add(player);
                if (entered) group.entered = true;
            }

            for (Map.Entry<String, ForestGroup> en : forestGroups.entrySet()) {
                ForestGroup group = en.getValue();
                ZoneConfig cfg = configFor(group.layer);
                String stateKey = en.getKey();

                if (group.entered) {
                    // 进区/远距传送/切层：只小首刷到 cap/3 上限（共享），并重置该区域层计时
                    int count = countRegionLayer(overworld, group.region, group.layer, group.players);
                    int want = Math.max(0, Math.min(cfg.burst, cfg.cap - count));
                    for (int i = 0; i < want; i++) {
                        ServerPlayerEntity p = group.players.get(i % group.players.size());
                        tryNaturalSpawn(overworld, p, 1, 6.0, 34.0, 48, group.layer, group.region);
                    }
                    REGION_LAST_SPAWN_MS.put(stateKey, now);
                    continue;
                }

                Long lastObj = REGION_LAST_SPAWN_MS.get(stateKey);
                if (lastObj == null) {
                    REGION_LAST_SPAWN_MS.put(stateKey, now);
                    continue;
                }
                if (now - lastObj < cfg.intervalMs) continue;
                REGION_LAST_SPAWN_MS.put(stateKey, now);
                int count = countRegionLayer(overworld, group.region, group.layer, group.players);
                if (count >= cfg.cap) continue;
                // 在组内玩家之间轮转，避免总刷在同一个玩家附近
                int idx = (int) ((now / Math.max(1L, cfg.intervalMs)) % group.players.size());
                ServerPlayerEntity p = group.players.get(idx);
                tryNaturalSpawn(overworld, p, 1, cfg.minDist, cfg.maxDist, cfg.attempts,
                        group.layer, group.region);
            }
        }
    }

    private static final class ForestGroup {
        final ForestRegion region;
        final ZoneKind layer;
        final List<ServerPlayerEntity> players = new ArrayList<>();
        boolean entered;

        ForestGroup(ForestRegion region, ZoneKind layer) {
            this.region = region;
            this.layer = layer;
        }
    }

    /**
     * B 区域共享配额计数：该「森林区域+层」在当前所有组内玩家 96 格活动范围内，去重后的自然魂兽数量。
     * 同一只魂兽被多名玩家覆盖只算 1 只，实现多玩家共享配额而非叠加密度。
     */
    private static int countRegionLayer(ServerWorld world, ForestRegion region, ZoneKind layer,
                                        List<ServerPlayerEntity> players) {
        Set<UUID> seen = new HashSet<>();
        for (ServerPlayerEntity p : players) {
            if (p.isSpectator()) continue;
            Box box = p.getBoundingBox().expand(96.0, 56.0, 96.0);
            List<MobEntity> list = world.getEntitiesByClass(MobEntity.class, box,
                    e -> e.getCommandTags().contains("dl_soulbeast")
                            && !e.getCommandTags().contains("dl_soulbeast_summoned")
                            && e.squaredDistanceTo(p) < 96.0 * 96.0);
            for (MobEntity m : list) {
                if (seen.contains(m.getUuid())) continue;
                BlockPos mp = m.getBlockPos();
                if (zoneOf(world, mp) != layer) continue;
                if (forestRegionAt(world, mp) != region) continue;
                seen.add(m.getUuid());
            }
        }
        return seen.size();
    }

    private static int countNearbyBeasts(ServerWorld world, ServerPlayerEntity player, double radius) {
        double maxSq = radius * radius;
        // v22 性能：按 96 格包围盒做空间检索（只查 MobEntity），不再遍历全维度所有实体
        net.minecraft.util.math.Box box = player.getBoundingBox().expand(radius, 56.0, radius);
        List<MobEntity> list = world.getEntitiesByClass(MobEntity.class, box,
                e -> e.getCommandTags().contains("dl_soulbeast") && e.squaredDistanceTo(player) < maxSq);
        return list.size();
    }

    /** 该方块是否能被魂兽站立/自动清理（空气、草、蕨、花、雪层等非固体可替换植被）。 */
    private static boolean isClearableSpace(ServerWorld world, BlockPos pos) {
        if (!world.getFluidState(pos).isEmpty()) return false;
        BlockState state = world.getBlockState(pos);
        if (state.isAir()) return true;
        if (state.isIn(BlockTags.LEAVES) || state.isIn(BlockTags.LOGS)) return false;
        return state.isReplaceable() || state.getCollisionShape(world, pos).isEmpty();
    }

    /**
     * v23：在 (x,z) 列自上而下寻找可站立的落脚点（返回魂兽脚部所在格 = 地面上方 1 格）。
     * 不再使用 MOTION_BLOCKING_NO_LEAVES 高度图：随整合包分发的「斗罗大陆」存档为外部工具预生成，
     * 区块的 NO_LEAVES / OCEAN_FLOOR 高度图未填充（恒为哨兵值 384，World.getTopY 会返回世界顶 320），
     * 旧逻辑每次都在 canSetBlock(320) 处 continue，导致该地图的星斗大森林/野外永远刷不出魂兽；
     * 而玩家新建世界时区块高度图正常，所以新世界有魂兽。这里改用 MOTION_BLOCKING 高度图作搜索上限
     * （若同样异常则退化为世界最高处），穿过树冠（树叶/原木）后落到第一块可站立的地面。
     */
    private static BlockPos findSpawnSpot(ServerWorld world, int x, int z, int refY) {
        int topLimit = world.getTopY() - 1;
        int bottomLimit = world.getBottomY() + 2;
        int hint = world.getTopY(Heightmap.Type.MOTION_BLOCKING, x, z);
        int startY;
        if (hint > bottomLimit && hint <= topLimit) {
            startY = hint;
        } else {
            // v1303 性能：高度图异常（哨兵 384）时不再从世界顶 320 逐格向下扫描，改从玩家高度上方 48 格（至少 96）开始
            startY = MathHelper.clamp(Math.max(refY + 48, 96), bottomLimit, topLimit);
        }
        for (int y = startY; y >= bottomLimit; y--) {
            BlockPos air = new BlockPos(x, y, z);
            BlockPos ground = air.down();
            BlockState gs = world.getBlockState(ground);
            if (gs.isAir()) continue;
            if (!gs.getFluidState().isEmpty()) {
                // 这一列是水面/水体：下方不会有可站立的陆地
                return null;
            }
            // 树冠（树叶/原木）穿过去继续往下找，最终落在树下的地面上
            if (gs.isIn(BlockTags.LEAVES) || gs.isIn(BlockTags.LOGS)) continue;
            if (!gs.isSolidBlock(world, ground)) continue;
            // 站立方格与头顶必须可容纳（空气或会被清理的草/花/雪层）
            if (!isClearableSpace(world, air) || !isClearableSpace(world, air.up())) continue;
            return air;
        }
        return null;
    }

    private static void tryNaturalSpawn(ServerWorld world, ServerPlayerEntity player, int count,
                                        double minDist, double maxDist, int attempts,
                                        ZoneKind requiredZone, ForestRegion requiredRegion) {
        for (int n = 0; n < count; n++) {
            boolean spawned = false;
            for (int attempt = 0; attempt < attempts; attempt++) {
                double angle;
                double dist;
                if (attempt < 10) {
                    angle = world.random.nextDouble() * Math.PI * 2.0;
                    dist = minDist + world.random.nextDouble() * (maxDist - minDist);
                } else {
                    int ringAttempt = attempt - 10;
                    angle = (ringAttempt * 2.399963229728653) + (world.random.nextDouble() - 0.5) * 0.5;
                    double frac = ((ringAttempt % 8) + 0.5) / 8.0;
                    dist = minDist + frac * (maxDist - minDist);
                }
                int x = MathHelper.floor(player.getX() + Math.cos(angle) * dist);
                int z = MathHelper.floor(player.getZ() + Math.sin(angle) * dist);
                // Never synchronously load a distant chunk just to reject it.
                if (!world.isChunkLoaded(x >> 4, z >> 4)) continue;
                // 先按目标列所在群系粗筛（与 shouldSuppressVanillaSpawns 一致取 y=64 采样），城市/宫殿等禁刷区直接跳过
                if (!isSoulBeastZone(world, new BlockPos(x, 64, z))) continue;
                BlockPos air = findSpawnSpot(world, x, z, player.getBlockY());
                if (air == null) continue;
                BlockPos ground = air.down();
                int y = air.getY();
                if (!world.canSetBlock(air)) continue;
                // 以落点地表群系判定，确保不会生成在城市/宫殿等受保护群系；v36 同时取得分层
                ZoneKind zone = zoneOf(world, ground);
                if (zone == ZoneKind.NONE || zone != requiredZone) continue;
                if (requiredRegion != null && forestRegionAt(world, ground) != requiredRegion) continue;
                if (isNearNpcOrVillage(world, new Vec3d(x + 0.5, y, z + 0.5))) continue;
                // findSpawnSpot 已校验地面为实心非树叶非原木、空气格可容纳；这里再清理占位植被，避免魂兽卡在草里/窒息
                String key = pickSpecies(world, zone);
                if (key == null) continue;
                if (!world.getBlockState(air).isAir()) {
                    world.setBlockState(air, Blocks.AIR.getDefaultState(), 3);
                }
                if (!world.getBlockState(air.up()).isAir()) {
                    world.setBlockState(air.up(), Blocks.AIR.getDefaultState(), 3);
                }
                int sp = RingMeta.speciesIdForKey(key);
                int year = rollYearForZone(world.random, sp, zone);
                MobEntity spawnedBeast = spawnAt(world, key, x + 0.5, y, z + 0.5, false, world.random, year);
                if (spawnedBeast != null) {
                    if (requiredRegion != null) {
                        spawnedBeast.addCommandTag("dl_beast_region_" + requiredRegion.name().toLowerCase(Locale.ROOT));
                        spawnedBeast.addCommandTag("dl_beast_layer_" + zone.name().toLowerCase(Locale.ROOT));
                    }
                    spawned = true;
                    break;
                }
            }
            if (!spawned) break;
        }
    }

    private static boolean isNearNpcOrVillage(ServerWorld world, Vec3d pos) {
        // v22 性能：用空间索引分类型查询，替代每次生成尝试都全维度遍历实体
        net.minecraft.util.math.Box vBox = new net.minecraft.util.math.Box(pos, pos).expand(24.0, 24.0, 24.0);
        if (!world.getEntitiesByClass(VillagerEntity.class, vBox, e -> true).isEmpty()) return true;
        // 剧情 NPC（含中心湖两只 21 格巨兽）：只保留 10 格净空，避免巨兽周围大片湖岸刷不出魂兽
        net.minecraft.util.math.Box nBox = new net.minecraft.util.math.Box(pos, pos).expand(10.0, 10.0, 10.0);
        return !world.getOtherEntities(null, nBox, e -> e.getCommandTags().contains("dl_story_npc")).isEmpty();
    }

    /**
     * v36 野外物种池（低阶）：只生成 5 种低阶常见魂兽（物种层级 1~2），绝不出现森林中高阶品种。
     */
    private static final String[] WILD_SPECIES = {
            "mandala_snake", "ghost_wolf", "earth_bear", "ice_snow_fox", "phoenix_tail_snake"
    };
    private static final int[] WILD_WEIGHTS = {30, 25, 20, 14, 11};

    /**
     * v36 魂兽森林·外层物种池（低中阶）：物种层级 1~3，共 10 种；
     * 排除 4~5 阶高阶物种（暗金恐爪熊、地穴蛛皇、极北雪猿、噬魂妖花、黄金鳄王、玄冰蛇皇），年份由 rollYearForZone 压至千年封顶。
     */
    private static final String[] FOREST_OUTER_SPECIES = {
            "mandala_snake", "ghost_wolf", "earth_bear", "gale_wolf", "purple_thunder_eagle",
            "man_face_spider", "phoenix_tail_snake", "ice_snow_fox", "amethyst_wing_lion", "icefield_scorpion"
    };
    private static final int[] FOREST_OUTER_WEIGHTS = {12, 10, 8, 9, 5, 8, 8, 6, 4, 4};

    /**
     * v1.3.1 魂兽森林·中层物种池（千年）：物种层级 2~4，共 11 种；年份强制 1000~9999。
     */
    private static final String[] FOREST_MIDDLE_SPECIES = {
            "phoenix_tail_snake", "earth_bear", "ice_snow_fox", "amethyst_wing_lion", "gale_wolf",
            "icefield_scorpion", "purple_thunder_eagle", "dark_gold_bear", "crypt_spider_empress",
            "polar_snow_ape", "soul_eater_flower"
    };
    private static final int[] FOREST_MIDDLE_WEIGHTS = {10, 10, 10, 9, 9, 8, 8, 8, 8, 8, 7};

    /**
     * v36 魂兽森林·核心区物种池（高阶）：只选用物种年份上限 ≥ 10000 的 10 种高阶魂兽（物种层级 3~5），
     * 权重向 4~5 阶倾斜；年份由 rollYearForZone 强制落在 10000~99000（万年以上）。
     */
    private static final String[] FOREST_CORE_SPECIES = {
            "amethyst_wing_lion", "gale_wolf", "icefield_scorpion", "purple_thunder_eagle",
            "dark_gold_bear", "crypt_spider_empress", "polar_snow_ape", "soul_eater_flower",
            "golden_crocodile_king", "xuanbing_snake_emperor"
    };
    private static final int[] FOREST_CORE_WEIGHTS = {6, 4, 6, 4, 12, 10, 10, 10, 7, 6};

    /**
     * v1.3.1 年份分层（严格按三大森林三层）：
     * - FOREST_OUTER 外层：100~999 年（百年魂兽）；
     * - FOREST_MIDDLE 中层：1000~9999 年（千年魂兽）；
     * - FOREST_CORE 核心：10000~99999 年（万年以上，按物种上限截断）；
     * - WILD 野外：保持物种区间且千年封顶（不出现万年）。
     */
    private static int rollYearForZone(net.minecraft.util.math.random.Random rnd, int sp, ZoneKind zone) {
        int min = RingMeta.yearMinOf(sp);
        int max = RingMeta.yearMaxOf(sp);
        if (min <= 0 || max <= 0) return 100;
        int lo;
        int hi;
        double exp = 1.8;
        switch (zone) {
            case FOREST_OUTER -> {
                lo = Math.max(100, min);
                hi = Math.min(999, max);
                exp = 1.6;
            }
            case FOREST_MIDDLE -> {
                lo = Math.max(1000, min);
                hi = Math.min(9999, max);
                exp = 1.45;
            }
            case FOREST_CORE -> {
                lo = Math.max(10000, min);
                hi = Math.min(99999, max);
                exp = 1.3;
            }
            default -> {
                lo = min;
                hi = Math.min(9999, max);
            }
        }
        if (hi <= lo) return Math.max(1, lo);
        double frac = Math.pow(rnd.nextDouble(), exp);
        return Math.max(lo, Math.min(hi, lo + (int) Math.round((hi - lo) * frac)));
    }

    private static String pickSpecies(ServerWorld world, ZoneKind zone) {
        return switch (zone) {
            case FOREST_CORE -> weightedPick(world, FOREST_CORE_SPECIES, FOREST_CORE_WEIGHTS);
            case FOREST_MIDDLE -> weightedPick(world, FOREST_MIDDLE_SPECIES, FOREST_MIDDLE_WEIGHTS);
            case FOREST_OUTER -> weightedPick(world, FOREST_OUTER_SPECIES, FOREST_OUTER_WEIGHTS);
            default -> weightedPick(world, WILD_SPECIES, WILD_WEIGHTS);
        };
    }

    private static String weightedPick(ServerWorld world, String[] keys, int[] weights) {
        int total = 0;
        for (int w : weights) total += w;
        int r = world.random.nextInt(Math.max(1, total));
        for (int i = 0; i < keys.length; i++) {
            r -= weights[i];
            if (r < 0) return keys[i];
        }
        return keys[0];
    }
}
