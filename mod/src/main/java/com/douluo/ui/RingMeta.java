package com.douluo.ui;

import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtList;
import net.minecraft.nbt.NbtString;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import java.util.HashMap;
import java.util.Map;

/**
 * v27 魂环年份 / 魂兽属性 元数据（服务端）：
 *  - 每一枚魂环都带有「年份」与「来源魂兽」两个属性（物品 NBT：dl_year / dl_sp）；
 *  - 年份决定档位：十年(1~99) / 百年(100~999) / 千年(1000~9999) / 万年(10000~99999) / 十万年(≥100000)；
 *  - 年份越高，魂技伤害加成越大（ringStrength，在 LivingEntityMixin 里乘进魂技伤害）；
 *  - 16 种魂兽 + 13 位 Boss 各有属性（毒 / 力量 / 冰 / 雷霆 / 火 / 暗影 / 生命 / 疾风 / 精神），
 *    魂环年份越高，对应属性在魂技命中时触发的效果越强；
 *  - 提供吸收上限规则：第 1~3 魂环位 ≤ 9999 年，第 4~6 魂环位 ≤ 99999 年，第 7~9 魂环位不限。
 *  - v28：魂环的年份来自「被击杀的那只魂兽自己的年份」（rollBeastYear 在魂兽出生时调用），
 *    不是掉落时随机 roll；同种魂兽不同个体年份不同（128 年的百年人面魔蛛 / 2260 年的千年人面魔蛛）。
 */
public final class RingMeta {
    public static final int ATTR_NONE = 0;
    public static final int ATTR_POISON = 1;
    public static final int ATTR_POWER = 2;
    public static final int ATTR_ICE = 3;
    public static final int ATTR_THUNDER = 4;
    public static final int ATTR_FIRE = 5;
    public static final int ATTR_SHADOW = 6;
    public static final int ATTR_LIFE = 7;
    public static final int ATTR_WIND = 8;
    public static final int ATTR_SPIRIT = 9;

    public static final String[] TIER_NAMES = {"", "十年", "百年", "千年", "万年", "十万年"};
    private static final Formatting[] TIER_COLORS = {
            Formatting.WHITE, Formatting.WHITE, Formatting.YELLOW, Formatting.LIGHT_PURPLE,
            Formatting.DARK_PURPLE, Formatting.RED
    };
    public static final String[] ATTR_CN = {
            "", "毒", "力量", "冰", "雷霆", "火", "暗影", "生命", "疾风", "精神"
    };
    public static final String[] ATTR_DESC = {
            "",
            "魂技命中附加中毒，年份越高毒伤越烈",
            "魂技伤害提升并附带强力击退",
            "魂技命中冰封迟滞敌人（缓慢 + 冻结）",
            "魂技命中引动雷霆追加伤害并麻痹敌人",
            "魂技命中点燃敌人持续灼烧",
            "魂技命中令敌人失明虚弱",
            "魂技命中为自身回复生命",
            "魂技命中后身法轻灵（迅捷）",
            "魂技命中震慑敌人精神（迟缓虚弱）"
    };
    private static final Formatting[] ATTR_COLORS = {
            Formatting.GRAY, Formatting.DARK_GREEN, Formatting.GOLD, Formatting.AQUA, Formatting.YELLOW,
            Formatting.RED, Formatting.DARK_PURPLE, Formatting.GREEN, Formatting.WHITE, Formatting.LIGHT_PURPLE
    };

    /**
     * 物种表（下标 = 魂环 NBT 里的 dl_sp）：
     * 1..16 与 SoulBeastManager.SPECIES 顺序一一对应；17..29 为 13 位 Boss。
     * { 名称, 属性, 年份下限, 年份上限 }，Boss 年份：大明/二明固定 10 万年，冰碧帝皇蝎 40 万年，
     * 深海魔鲸王 99 万年，其余人类 Boss 10 万~30 万年随机。
     */
    public static final String[] SP_KEY = {
            "",
            "mandala_snake", "man_face_spider", "ghost_wolf", "phoenix_tail_snake",
            "earth_bear", "ice_snow_fox", "amethyst_wing_lion", "gale_wolf",
            "icefield_scorpion", "purple_thunder_eagle", "dark_gold_bear", "crypt_spider_empress",
            "polar_snow_ape", "soul_eater_flower", "golden_crocodile_king", "xuanbing_snake_emperor",
            "titan_ape", "azure_bull_python", "ice_scorpion", "deep_sea_whale", "hu_lie_na",
            "xie_yue", "yan", "gu_rong", "tang_hao", "bo_sai_xi", "tang_chen", "tang_san", "bi_dong"
    };
    public static final String[] SP_CN = {
            "",
            "曼陀罗蛇", "人面魔蛛", "幽冥狼", "凤尾鸡冠蛇",
            "大地暴熊", "冰晶雪狐", "紫晶翼狮", "疾风魔狼",
            "冰原冰蝎", "紫雷鹰", "暗金恐爪熊", "地穴蛛皇",
            "极北雪猿", "噬魂妖花", "黄金鳄王", "玄冰蛇皇",
            "泰坦巨猿", "天青牛蟒", "冰碧帝皇蝎", "深海魔鲸王", "胡列娜",
            "邪月", "焱", "骨斗罗·古榕", "昊天斗罗·唐昊", "海神斗罗·波塞西", "修罗斗罗·唐晨", "海神·唐三", "教皇·比比东"
    };
    private static final int[] SP_ATTR = {
            0,
            ATTR_POISON, ATTR_POISON, ATTR_SHADOW, ATTR_WIND,
            ATTR_POWER, ATTR_ICE, ATTR_THUNDER, ATTR_WIND,
            ATTR_ICE, ATTR_THUNDER, ATTR_POWER, ATTR_SHADOW,
            ATTR_ICE, ATTR_SPIRIT, ATTR_POWER, ATTR_ICE,
            ATTR_POWER, ATTR_LIFE, ATTR_ICE, ATTR_POWER, ATTR_SPIRIT,
            ATTR_WIND, ATTR_FIRE, ATTR_POWER, ATTR_POWER, ATTR_LIFE, ATTR_SHADOW, ATTR_SPIRIT, ATTR_POISON
    };
    /**
     * v28：魂兽「个体年份」区间。同一种魂兽每次生成时都会在区间内随机确定一个自己的年份
     * （例如人面魔蛛可能是 128 年的百年个体，也可能是 2260 年的千年个体），
     * 区间横跨多个档位：低年份个体常见、高年份个体稀少（指数分布）。
     */
    private static final int[] SP_YMIN = {
            0,
            50, 60, 50, 120,
            120, 120, 800, 800,
            800, 800, 3000, 3000,
            3000, 3000, 20000, 20000,
            100000, 100000, 399900, 1000000, 100000, 100000, 100000, 100000, 100000, 100000, 100000, 100000, 100000
    };
    private static final int[] SP_YMAX = {
            0,
            2500, 3000, 2800, 7000,
            7000, 7000, 20000, 20000,
            20000, 20000, 80000, 80000,
            80000, 80000, 99000, 99000,
            100000, 100000, 399900, 1000000, 300000, 300000, 300000, 300000, 300000, 300000, 300000, 300000, 300000
    };

    private static final Map<String, Integer> KEY_TO_ID = new HashMap<>();

    static {
        for (int i = 1; i < SP_KEY.length; i++) {
            KEY_TO_ID.put(SP_KEY[i], i);
        }
    }

    private RingMeta() {
    }

    public static int speciesIdForKey(String key) {
        if (key == null) return 0;
        Integer id = KEY_TO_ID.get(key);
        return id == null ? 0 : id;
    }

    public static String speciesName(int sp) {
        return (sp > 0 && sp < SP_CN.length) ? SP_CN[sp] : "未知魂兽";
    }

    public static int attrOfSpecies(int sp) {
        return (sp > 0 && sp < SP_ATTR.length) ? SP_ATTR[sp] : ATTR_NONE;
    }

    public static int attrOfRing(Scoreboard sb, ServerPlayerEntity p, int slot) {
        int sp = readScore(sb, p, "dl_ringsp" + slot);
        return attrOfSpecies(sp);
    }

    public static String attrName(int attr) {
        return (attr > 0 && attr < ATTR_CN.length) ? ATTR_CN[attr] : "无";
    }

    /** 年份 → 档位 1..5（0 = 无效年份）。 */
    /** Only the Ice Empress's fresh imprint gains the final hundred years during fusion. */
    public static int boundYear(int species,int acquired){
        return species==19 && acquired==399900?400000:acquired;
    }

    public static int tierOfYear(int y) {
        if (y <= 0) return 0;
        if (y < 100) return 1;
        if (y < 1000) return 2;
        if (y < 10000) return 3;
        if (y < 100000) return 4;
        return 5;
    }

    /** 旧魂环（无 dl_year）按档位取默认年份。 */
    public static int defaultYearForTier(int tier) {
        return switch (MathHelper.clamp(tier, 1, 5)) {
            case 1 -> 50;
            case 2 -> 500;
            case 3 -> 5000;
            case 4 -> 50000;
            default -> 100000;
        };
    }

    /**
     * 单枚魂环的「魂技伤害强度系数」：年份越高越强，档位内线性递增，跨档有跃升：
     *   十年 0.02~0.04 ｜ 百年 0.04~0.08 ｜ 千年 0.08~0.16 ｜ 万年 0.16~0.30 ｜ 十万年 0.30~0.35。
     */
    public static double ringStrength(int y) {
        if (y <= 0) return 0.0;
        if (y < 100) return 0.02 + 0.02 * (y / 100.0);
        if (y < 1000) return 0.04 + 0.04 * ((y - 100) / 900.0);
        if (y < 10000) return 0.08 + 0.08 * ((y - 1000) / 9000.0);
        if (y < 100000) return 0.16 + 0.14 * ((y - 10000) / 90000.0);
        return 0.30 + 0.05 * Math.min(1.0, Math.log10(y / 100000.0) + 0.0);
    }

    /** 颜色名（用于物品名 JSON 的 color 字段）。 */
    private static String tierColorName(int tier) {
        return switch (MathHelper.clamp(tier, 1, 5)) {
            case 1 -> "white";
            case 2 -> "yellow";
            case 3 -> "light_purple";
            case 4 -> "dark_purple";
            default -> "red";
        };
    }

    private static String attrColorName(int attr) {
        return switch (attr) {
            case ATTR_POISON -> "dark_green";
            case ATTR_POWER -> "gold";
            case ATTR_ICE -> "aqua";
            case ATTR_THUNDER -> "yellow";
            case ATTR_FIRE -> "red";
            case ATTR_SHADOW -> "dark_purple";
            case ATTR_LIFE -> "green";
            case ATTR_WIND -> "white";
            case ATTR_SPIRIT -> "light_purple";
            default -> "gray";
        };
    }

    public static String fmtYear(int y) {
        return String.format("%,d", y);
    }

    /** v1.3.4：盘膝吸收魂环时长（秒）：十年 5 / 百年 10 / 千年 20 / 万年 30 / 十万年 40 / 百万年及以上 45。 */
    public static int absorbSecondsForYear(int year) {
        int y = year > 0 ? year : 50;
        if (y < 100) return 5;
        if (y < 1000) return 10;
        if (y < 10_000) return 20;
        if (y < 100_000) return 30;
        if (y < 1_000_000) return 40;
        return 45;
    }

    /** 给击杀掉落的魂环物品写入年份 / 来源兽种（NBT + 名称 + Lore + 贴图档位 CMD 2101..2105）。 */
    public static void writeRingItem(ItemStack stack, int year, int sp) {
        if (stack == null || stack.isEmpty()) return;
        int tier = Math.max(1, tierOfYear(year));
        int attr = attrOfSpecies(sp);
        NbtCompound nbt = stack.getOrCreateNbt();
        nbt.putInt("dl_year", year);
        nbt.putInt("dl_sp", sp);
        nbt.putInt("CustomModelData", 2100 + tier);
        NbtCompound display = nbt.contains("display") ? nbt.getCompound("display") : new NbtCompound();
        display.putString("Name", Text.Serializer.toJson(
                Text.literal((year>=1000000?"百万年":TIER_NAMES[tier]) + "魂环·" + speciesName(sp) + "（" + fmtYear(year) + "年）")
                        .formatted(TIER_COLORS[tier], Formatting.BOLD)));
        NbtList lore = new NbtList();
        lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                "魂环年份：" + fmtYear(year) + " 年（" + (year>=1000000?"百万年":TIER_NAMES[tier]) + "）").formatted(Formatting.GRAY))));
        if(sp==19 && year==399900)lore.add(NbtString.of(Text.Serializer.toJson(
                Text.literal("冰帝印记 · 融合完成后为 400,000 年").formatted(Formatting.AQUA))));
        if(sp==20 && year>=1000000)lore.add(NbtString.of(Text.Serializer.toJson(
                Text.literal("魔鲸王 · 牵引时亮紫，归位时赤金").formatted(Formatting.GOLD))));
        if (attr > 0) {
            lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                    "魂兽属性：" + ATTR_CN[attr] + " — " + ATTR_DESC[attr])
                    .formatted(Formatting.valueOf(attrColorName(attr).toUpperCase())))));
        }
        lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                "魂技威力加成：+" + Math.round(ringStrength(year) * 100) + "%（魂环越强，魂技伤害越高）").formatted(Formatting.GOLD))));
        lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                "吸收上限：第1~3环≤9999年 ｜ 第4~6环≤99999年 ｜ 第7环起不限").formatted(Formatting.DARK_GRAY))));
        lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                "潜行 + 右键引导跟随，再按一次收存").formatted(Formatting.AQUA))));
        lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                "右键盘膝吸收 · 时长 " + absorbSecondsForYear(year) + " 秒 · 需魂力：下一环位 × 10").formatted(Formatting.GRAY))));
        lore.add(NbtString.of(Text.Serializer.toJson(Text.literal(
                "盘膝期间不可移动/攻击，受击会打断且魂环不消耗").formatted(Formatting.GRAY))));
        display.put("Lore", lore);
        nbt.put("display", display);
    }

    /** 物种年份下限（sp 1..29）。 */
    public static int yearMinOf(int sp) {
        return (sp > 0 && sp < SP_YMIN.length) ? SP_YMIN[sp] : 0;
    }

    /** 物种年份上限（sp 1..29）。 */
    public static int yearMaxOf(int sp) {
        return (sp > 0 && sp < SP_YMAX.length) ? SP_YMAX[sp] : 0;
    }

    /** 档位对应的聊天颜色代码（十年白 / 百年黄 / 千年浅紫 / 万年深紫 / 十万年红）。 */
    public static String tierColorCode(int tier) {
        return switch (MathHelper.clamp(tier, 1, 5)) {
            case 1 -> "§f";
            case 2 -> "§e";
            case 3 -> "§d";
            case 4 -> "§5";
            default -> "§c";
        };
    }

    /** 魂兽名条：基础名字 + 该个体自己的年份与档位（例：§7人面魔蛛 §8· §e128年 §8（百年））。 */
    public static String beastNameplate(String base, int year) {
        int t = Math.max(1, tierOfYear(year));
        return base + " §8· " + tierColorCode(t) + fmtYear(year) + "年 §8（" + (year>=1_000_000?"百万年":TIER_NAMES[t]) + "）";
    }

    /**
     * v28：魂兽出生时确定的「个体年份」——同种魂兽每次生成都可能不同（指数分布，低年份常见、高年份稀少），
     * 跨档位（例如人面魔蛛 60~3000 年：可能是 128 年的百年个体，也可能是 2260 年的千年个体）。
     * 掉落魂环的年份 = 这只魂兽自己的年份，不再在掉落时随机 roll。
     */
    public static int rollBeastYear(net.minecraft.util.math.random.Random rnd, int sp) {
        if (sp <= 0 || sp >= SP_YMIN.length) return 1000;
        int min = SP_YMIN[sp];
        int max = SP_YMAX[sp];
        if (max <= min) return min;
        double frac = Math.pow(rnd.nextDouble(), 2.0);
        int y = min + (int) Math.round((max - min) * frac);
        return Math.max(min, Math.min(max, y));
    }

    /** @deprecated v28 起年份由魂兽个体决定，请使用 {@link #rollBeastYear}。 */
    @Deprecated
    public static int randomYear(net.minecraft.util.math.random.Random rnd, int sp) {
        return rollBeastYear(rnd, sp);
    }

    private static int readScore(Scoreboard sb, ServerPlayerEntity p, String obj) {
        ScoreboardObjective o = sb.getObjective(obj);
        if (o == null) return 0;
        ScoreboardPlayerScore s = sb.getPlayerScore(p.getName().getString(), o);
        return s == null ? 0 : s.getScore();
    }

    /** 读取玩家第 slot(1..9) 魂环的年份；老存档无年份时按档位取默认值；未吸收返回 0。 */
    public static int ringYear(Scoreboard sb, ServerPlayerEntity p, int slot) {
        int rings = MathHelper.clamp(readScore(sb, p, "dl_rings"), 0, 9);
        if (slot < 1 || slot > rings) return 0;
        int y = readScore(sb, p, "dl_ringyr" + slot);
        if (y > 0) return y;
        int tier = MathHelper.clamp(readScore(sb, p, "dl_ring" + slot), 1, 5);
        return defaultYearForTier(tier);
    }

    /** 玩家全部魂环的魂技伤害总加成（Σ ringStrength）。 */
    public static double totalBonus(Scoreboard sb, ServerPlayerEntity p) {
        int rings = MathHelper.clamp(readScore(sb, p, "dl_rings"), 0, 9);
        double sum = 0.0;
        for (int i = 1; i <= rings; i++) {
            sum += ringStrength(ringYear(sb, p, i));
        }
        return sum;
    }

    /** 每个魂环属性累计强度（v1.3.3：保留所有年份收益，逐环独立累计）。 */
    public static double[] attrAccum(Scoreboard sb, ServerPlayerEntity p) {
        double[] acc = new double[ATTR_CN.length];
        int rings = MathHelper.clamp(readScore(sb, p, "dl_rings"), 0, 9);
        for (int i = 1; i <= rings; i++) {
            int sp = readScore(sb, p, "dl_ringsp" + i);
            int attr = attrOfSpecies(sp);
            if (attr <= 0) continue;
            acc[attr] += ringStrength(ringYear(sb, p, i));
        }
        return acc;
    }

    /** 主导属性及强度（按该属性全部魂环的 ringStrength 求和；没有带属性的魂环返回 {0,0}）。 */
    public static double[] dominantAttribute(Scoreboard sb, ServerPlayerEntity p) {
        double[] acc = attrAccum(sb, p);
        int best = 0;
        for (int a = 1; a < acc.length; a++) {
            if (acc[a] > acc[best]) best = a;
        }
        return new double[]{best, best > 0 ? acc[best] : 0.0, acc.length > 0 ? acc[best] : 0};
    }

    /**
     * v1.3.3 混搭属性增伤：主属性 100% 生效，其余属性各保留 30% 特性收益（不再只认单一最强属性）。
     */
    public static double totalDamageMultiplier(Scoreboard sb, ServerPlayerEntity p) {
        double[] acc = attrAccum(sb, p);
        int best = 0;
        for (int a = 1; a < acc.length; a++) {
            if (acc[a] > acc[best]) best = a;
        }
        double bonus = 0.0;
        for (int a = 1; a < acc.length; a++) {
            if (acc[a] <= 0.0) continue;
            double extra = attrDamageMultiplier(a, acc[a]) - 1.0;
            if (extra > 0.0) bonus += (a == best ? 1.0 : 0.30) * extra;
        }
        return 1.0 + bonus;
    }

    /** 第 slot(1..9) 魂环的属性（0 = 无 / 空位）。 */
    public static int ringAttr(Scoreboard sb, ServerPlayerEntity p, int slot) {
        return attrOfSpecies(readScore(sb, p, "dl_ringsp" + slot));
    }

    /** 属性对魂技伤害的额外倍率（力量 / 雷霆 / 火 附带额外增伤，其余属性为状态效果）。 */
    public static double attrDamageMultiplier(int attr, double power) {
        if (power <= 0.0) return 1.0;
        return switch (attr) {
            case ATTR_POWER -> 1.0 + power * 0.60;
            case ATTR_THUNDER -> 1.0 + power * 0.35;
            case ATTR_FIRE -> 1.0 + power * 0.15;
            default -> 1.0;
        };
    }

    /**
     * 自定义毒伤：原版蜘蛛类载体（SpiderEntity.canHaveStatusEffect）对 POISON 状态效果免疫，
     * 人面魔蛛 / 地穴蛛皇等蛛类魂兽靠原版中毒会“吞掉”毒属性效果，这里按秒补一段魔法毒伤。
     * 结构：uuid -> { 结束时刻 ms, 每跳伤害 ×1000, 下一跳时刻 ms }
     */
    private static final Map<java.util.UUID, long[]> CUSTOM_POISON = new java.util.concurrent.ConcurrentHashMap<>();

    /** 给目标挂自定义毒伤（毒属性命中且原版中毒被免疫时调用）。 */
    public static void addCustomPoison(net.minecraft.entity.LivingEntity target, double power) {
        long now = System.currentTimeMillis();
        long durMs = (long) (70 + power * 160) * 50L;
        long perTick = (long) ((0.6 + power * 3.0) * 1000.0); // 每秒伤害：千年 ≈0.9，十万年 ≈1.5
        long[] st = CUSTOM_POISON.get(target.getUuid());
        if (st == null || st[0] < now) {
            st = new long[]{now + durMs, perTick, now + 700L};
        } else {
            st[0] = Math.max(st[0], now + durMs);
            st[1] = Math.max(st[1], perTick);
        }
        CUSTOM_POISON.put(target.getUuid(), st);
    }

    /** 每服务器 tick 调用：推进自定义毒伤（每秒跳一次魔法伤害 + 绿泡粒子）。 */
    public static void tickPoison(net.minecraft.server.MinecraftServer server) {
        if (CUSTOM_POISON.isEmpty()) return;
        long now = System.currentTimeMillis();
        java.util.Iterator<Map.Entry<java.util.UUID, long[]>> it = CUSTOM_POISON.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<java.util.UUID, long[]> e = it.next();
            long[] st = e.getValue();
            if (st[0] < now) {
                it.remove();
                continue;
            }
            if (st[2] > now) continue;
            st[2] = now + 1000L;
            net.minecraft.entity.LivingEntity t = null;
            for (ServerWorld w : server.getWorlds()) {
                net.minecraft.entity.Entity en = w.getEntity(e.getKey());
                if (en instanceof net.minecraft.entity.LivingEntity le) {
                    t = le;
                    break;
                }
            }
            if (t == null || !t.isAlive()) {
                it.remove();
                continue;
            }
            try {
                if (t.getWorld() instanceof ServerWorld tw) {
                    t.damage(tw.getDamageSources().magic(), (float) (st[1] / 1000.0));
                    tw.spawnParticles(net.minecraft.particle.ParticleTypes.ITEM_SLIME,
                            t.getX(), t.getY() + t.getHeight() * 0.6, t.getZ(), 6, 0.35, 0.35, 0.35, 0.02);
                }
            } catch (Throwable ignored) {
            }
        }
    }

    /**
     * v27 魂技命中时按主导魂环属性附加效果（由 LivingEntityMixin 在伤害成功后调用）：
     * 只加状态效果 / 击退 / 回血 / 粒子，不再递归调用 damage，避免无限递归。
     */
    public static void applyAttributeHit(ServerPlayerEntity player, net.minecraft.entity.LivingEntity target,
                                         int attr, double power) {
        if (attr <= 0 || power <= 0.0) return;
        if (!(target.getWorld() instanceof ServerWorld world)) return;
        double p = Math.min(1.5, power);
        Vec3d mid = target.getPos().add(0.0, target.getHeight() * 0.55, 0.0);
        switch (attr) {
            case ATTR_POISON -> {
                CombatEvents.fx(target,CombatEvents.POISON,80);
                int amp = p >= 0.30 ? 1 : 0;
                boolean vanillaOk = target.addStatusEffect(
                        new StatusEffectInstance(StatusEffects.POISON, 70 + (int) (p * 160), amp, false, true));
                if (!vanillaOk) addCustomPoison(target, p); // 蛛类载体免疫原版中毒 → 走自定义毒伤
                world.spawnParticles(net.minecraft.particle.ParticleTypes.ITEM_SLIME,
                        mid.x, mid.y, mid.z, 8, 0.45, 0.45, 0.45, 0.02);
            }
            case ATTR_POWER -> {
                Vec3d d = target.getPos().subtract(player.getPos());
                Vec3d flat = new Vec3d(d.x, 0.0, d.z);
                if (flat.lengthSquared() < 1e-4) flat = new Vec3d(0.0, 0.0, 1.0);
                flat = flat.normalize();
                double k = 0.30 + p * 0.85;
                target.addVelocity(flat.x * k, 0.16, flat.z * k);
                target.velocityModified = true;
                world.spawnParticles(net.minecraft.particle.ParticleTypes.CRIT,
                        mid.x, mid.y, mid.z, 12, 0.5, 0.5, 0.5, 0.12);
            }
            case ATTR_ICE -> {
                CombatEvents.fx(target,CombatEvents.SLOW,70);
                int amp = p >= 0.30 ? 1 : 0;
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 70 + (int) (p * 120), amp, false, true));
                try {
                    target.setFrozenTicks(Math.max(target.getFrozenTicks(), 100 + (int) (p * 260)));
                } catch (Throwable ignored) {
                }
                world.spawnParticles(net.minecraft.particle.ParticleTypes.SNOWFLAKE,
                        mid.x, mid.y, mid.z, 12, 0.45, 0.45, 0.45, 0.03);
            }
            case ATTR_THUNDER -> {
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 40, 0, false, true));
                world.spawnParticles(net.minecraft.particle.ParticleTypes.ELECTRIC_SPARK,
                        mid.x, mid.y, mid.z, 14, 0.4, 0.5, 0.4, 0.25);
                world.playSound(null, target.getX(), target.getY(), target.getZ(),
                        net.minecraft.sound.SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER,
                        net.minecraft.sound.SoundCategory.PLAYERS, 0.45f, 1.6f);
            }
            case ATTR_FIRE -> {
                target.setOnFireFor(4 + (int) (p * 10.0));
                world.spawnParticles(net.minecraft.particle.ParticleTypes.FLAME,
                        mid.x, mid.y, mid.z, 12, 0.4, 0.45, 0.4, 0.04);
            }
            case ATTR_SHADOW -> {
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.BLINDNESS, 70, 0, false, true));
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 80 + (int) (p * 80), 0, false, true));
                world.spawnParticles(net.minecraft.particle.ParticleTypes.PORTAL,
                        mid.x, mid.y, mid.z, 16, 0.45, 0.6, 0.45, 0.15);
            }
            case ATTR_LIFE -> {
                float heal = (float) (1.0 + p * 8.0);
                if (player.isAlive()) player.heal(heal);
                world.spawnParticles(net.minecraft.particle.ParticleTypes.HEART,
                        player.getX(), player.getY() + 1.2, player.getZ(), 5, 0.4, 0.4, 0.4, 0.02);
                world.spawnParticles(net.minecraft.particle.ParticleTypes.HAPPY_VILLAGER,
                        mid.x, mid.y, mid.z, 8, 0.4, 0.4, 0.4, 0.02);
            }
            case ATTR_WIND -> {
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, 80 + (int) (p * 80), 0, false, true));
                world.spawnParticles(net.minecraft.particle.ParticleTypes.CLOUD,
                        mid.x, mid.y, mid.z, 10, 0.45, 0.3, 0.45, 0.05);
            }
            case ATTR_SPIRIT -> {
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 70 + (int) (p * 80), 1, false, true));
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.WEAKNESS, 70, 0, false, true));
                world.spawnParticles(net.minecraft.particle.ParticleTypes.ENCHANT,
                        mid.x, mid.y, mid.z, 10, 0.4, 0.4, 0.4, 0.4);
            }
            default -> {
            }
        }
    }
}