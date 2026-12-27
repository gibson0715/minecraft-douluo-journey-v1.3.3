package com.douluo.ui;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * v1.3.0 唐门工坊配方数据（锻造 + 炼药），服务端校验与客户端工坊 UI 共用。
 * 配方 ID 固定：0..10 锻造，100..105 炼药。
 */
public final class WorkshopData {
    private WorkshopData() {}

    public record Ingredient(String key, int count) {
        public boolean isCmd() {
            return key.startsWith("cmd:");
        }

        public int cmd() {
            return Integer.parseInt(key.substring(4));
        }
    }

    /** outputKind: "cmd" 或 "vanilla"。 */
    public record Recipe(int id, String profession, int reqLevel, int exp, String name,
                         List<Ingredient> inputs, String outputKind, String outputKey, int outputCount) {}

    public static final String FORGE = "forge";
    public static final String ALCHEMY = "alch";

    private static final List<Recipe> RECIPES = new ArrayList<>();
    private static final Map<Integer, Recipe> BY_ID = new LinkedHashMap<>();

    private static Ingredient cmd(int id, int count) {
        return new Ingredient("cmd:" + id, count);
    }

    private static Ingredient van(String id, int count) {
        return new Ingredient("minecraft:" + id, count);
    }

    private static void add(int id, String prof, int lv, int exp, String name, List<Ingredient> in,
                            String outKind, String outKey, int outCount) {
        Recipe r = new Recipe(id, prof, lv, exp, name, in, outKind, outKey, outCount);
        RECIPES.add(r);
        BY_ID.put(id, r);
    }

    static {
        // ===== 锻造（唐门工坊 / 唐门暗器并入锻造）=====
        // v1.3.2：删除原 ID 0「百年魂骨匣」配方（百年~百万年魂骨改由 5 枚魂骨碎片右键融合随机开出）
        add(1, FORGE, 3, 22, "千年魂骨匣", List.of(
                cmd(CustomItems.CMD_BONE_SHARD, 12), cmd(CustomItems.CMD_CRYSTAL, 4), cmd(CustomItems.CMD_GOLD, 40)),
                "cmd", String.valueOf(SoulBoneData.CMD_BOX_BASE + 1), 1);
        add(2, FORGE, 6, 36, "万年魂骨匣", List.of(
                cmd(CustomItems.CMD_BONE_SHARD, 25), cmd(CustomItems.CMD_CRYSTAL, 12), cmd(CustomItems.CMD_GOLD, 120)),
                "cmd", String.valueOf(SoulBoneData.CMD_BOX_BASE + 2), 1);
        add(3, FORGE, 9, 60, "十万年魂骨匣", List.of(
                cmd(SoulBoneData.CMD_BOX_BASE + 2, 2), cmd(CustomItems.CMD_CRYSTAL, 40), cmd(CustomItems.CMD_GOLD, 300)),
                "cmd", String.valueOf(SoulBoneData.CMD_BOX_BASE + 3), 1);
        add(4, FORGE, 1, 8, "唐门·袖箭匣 ×8", List.of(
                van("iron_ingot", 4), van("string", 2), cmd(CustomItems.CMD_GOLD, 5)),
                "cmd", String.valueOf(CustomItems.CMD_XIUJIAN), 8);
        add(5, FORGE, 2, 12, "唐门·诸葛神弩箭匣 ×6", List.of(
                van("iron_ingot", 6), van("stick", 4), van("redstone", 2), cmd(CustomItems.CMD_GOLD, 12)),
                "cmd", String.valueOf(CustomItems.CMD_BOLT), 6);
        add(6, FORGE, 4, 20, "唐门·暴雨梨花针 ×2", List.of(
                van("iron_ingot", 8), van("gold_ingot", 4), cmd(CustomItems.CMD_CRYSTAL, 2), cmd(CustomItems.CMD_GOLD, 25)),
                "cmd", String.valueOf(CustomItems.CMD_LIANHUA), 2);
        add(7, FORGE, 7, 45, "唐门·佛怒唐莲", List.of(
                cmd(CustomItems.CMD_LIANHUA, 2), cmd(SoulBoneData.CMD_BOX_BASE + 1, 1), van("diamond", 3),
                cmd(CustomItems.CMD_CRYSTAL, 2), cmd(CustomItems.CMD_GOLD, 80)),
                "cmd", String.valueOf(CustomItems.CMD_TANGLIAN), 1);
        add(8, FORGE, 1, 5, "唐门·秘境令", List.of(
                van("iron_ingot", 2), van("gold_ingot", 1), cmd(CustomItems.CMD_GOLD, 8)),
                "cmd", String.valueOf(CustomItems.CMD_TOKEN), 1);
        add(9, FORGE, 4, 18, "唐门绝学·玄玉手", List.of(
                cmd(CustomItems.CMD_CRYSTAL, 10), cmd(CustomItems.CMD_GOLD, 40), van("diamond", 3)),
                "cmd", String.valueOf(CustomItems.CMD_XUANYU), 1);
        add(10, FORGE, 5, 22, "唐门绝学·控鹤擒龙", List.of(
                cmd(CustomItems.CMD_CRYSTAL, 16), cmd(CustomItems.CMD_GOLD, 60), van("diamond_block", 1)),
                "cmd", String.valueOf(CustomItems.CMD_KONGHE), 1);

        // ===== 炼药（冰火两仪眼体系）=====
        add(100, ALCHEMY, 1, 6, "冰火灵液", List.of(
                cmd(CustomItems.CMD_HERB_COMMON, 2), cmd(CustomItems.CMD_CRYSTAL, 1), cmd(CustomItems.CMD_GOLD, 3)),
                "cmd", String.valueOf(CustomItems.CMD_YINYE), 1);
        add(101, ALCHEMY, 1, 8, "疗伤药 ×2", List.of(
                cmd(CustomItems.CMD_HERB_COMMON, 3), cmd(CustomItems.CMD_YINYE, 1), cmd(CustomItems.CMD_GOLD, 5)),
                "cmd", String.valueOf(CustomItems.CMD_HEAL_POTION), 2);
        add(102, ALCHEMY, 2, 12, "魂力药剂", List.of(
                cmd(CustomItems.CMD_HERB_COMMON, 2), cmd(CustomItems.CMD_YINYE, 1), cmd(CustomItems.CMD_CRYSTAL, 1), cmd(CustomItems.CMD_GOLD, 8)),
                "cmd", String.valueOf(CustomItems.CMD_MANA_POTION), 1);
        add(103, ALCHEMY, 3, 10, "解毒剂 ×2", List.of(
                cmd(CustomItems.CMD_HERB_COMMON, 2), cmd(CustomItems.CMD_YINYE, 1), cmd(CustomItems.CMD_GOLD, 4)),
                "cmd", String.valueOf(CustomItems.CMD_ANTIDOTE), 2);
        add(104, ALCHEMY, 4, 20, "冰火玉露丸", List.of(
                cmd(CustomItems.CMD_YINYE, 2), cmd(CustomItems.CMD_HERB_COMMON, 4), cmd(CustomItems.CMD_CRYSTAL, 1), cmd(CustomItems.CMD_GOLD, 15)),
                "cmd", String.valueOf(CustomItems.CMD_PILL), 1);
        add(105, ALCHEMY, 6, 30, "九转还魂丹（疗伤药 ×4）", List.of(
                cmd(CustomItems.CMD_YINYE, 3), cmd(CustomItems.CMD_HERB_COMMON, 6), cmd(CustomItems.CMD_CRYSTAL, 3), cmd(CustomItems.CMD_GOLD, 25)),
                "cmd", String.valueOf(CustomItems.CMD_HEAL_POTION), 4);
        // V1.4.1 7B：冰火阴阳培育进阶炼丹
        add(106, ALCHEMY, 5, 24, "冰火双生莲", List.of(
                cmd(CustomItems.CMD_HERB_BING, 1), cmd(CustomItems.CMD_HERB_HUO, 1),
                cmd(CustomItems.CMD_YINYE, 2), cmd(CustomItems.CMD_CRYSTAL, 1)),
                "cmd", String.valueOf(CustomItems.CMD_HERB_SHUANGLIAN), 1);
        add(107, ALCHEMY, 7, 32, "冰心回魂丹", List.of(
                cmd(CustomItems.CMD_HERB_SHUANGLIAN, 1), cmd(CustomItems.CMD_YINYE, 1),
                cmd(CustomItems.CMD_CRYSTAL, 2), cmd(CustomItems.CMD_GOLD, 20)),
                "cmd", String.valueOf(CustomItems.CMD_BINGXIN_PILL), 1);
        add(108, ALCHEMY, 7, 32, "赤阳淬体丹", List.of(
                cmd(CustomItems.CMD_HERB_SHUANGLIAN, 1), cmd(CustomItems.CMD_HERB_COMMON, 4),
                cmd(CustomItems.CMD_CRYSTAL, 2), cmd(CustomItems.CMD_GOLD, 20)),
                "cmd", String.valueOf(CustomItems.CMD_CHIYANG_PILL), 1);
        add(109, ALCHEMY, 9, 45, "阴阳洗练散", List.of(
                cmd(CustomItems.CMD_HERB_YINZHI, 1), cmd(CustomItems.CMD_HERB_SHUANGLIAN, 1),
                cmd(CustomItems.CMD_YINYE, 2), cmd(CustomItems.CMD_CRYSTAL, 4)),
                "cmd", String.valueOf(CustomItems.CMD_YINYANG_POWDER), 1);
        add(110, ALCHEMY, 1, 5, "冰火灵种 ×3", List.of(
                cmd(CustomItems.CMD_HERB_COMMON, 2), cmd(CustomItems.CMD_YINYE, 1)),
                "cmd", String.valueOf(CustomItems.CMD_HERB_SEED), 3);
    }

    public static List<Recipe> all() {
        return RECIPES;
    }

    public static List<Recipe> byProfession(String prof) {
        List<Recipe> out = new ArrayList<>();
        for (Recipe r : RECIPES) {
            if (r.profession().equals(prof)) out.add(r);
        }
        return out;
    }

    public static Recipe find(int id) {
        return BY_ID.get(id);
    }

    public static String professionName(String prof) {
        return FORGE.equals(prof) ? "锻造" : "炼药";
    }

    public static String ingredientName(Ingredient ing) {
        if (ing.isCmd()) {
            return CustomItems.nameOf(ing.cmd());
        }
        String key = ing.key();
        int idx = key.indexOf(':');
        String id = idx >= 0 ? key.substring(idx + 1) : key;
        return switch (id) {
            case "iron_ingot" -> "铁锭";
            case "gold_ingot" -> "金锭";
            case "gold_block" -> "金块";
            case "diamond" -> "钻石";
            case "diamond_block" -> "钻石块";
            case "stick" -> "木棍";
            case "string" -> "线";
            case "redstone" -> "红石";
            default -> id;
        };
    }

    public static String outputName(Recipe r) {
        if ("cmd".equals(r.outputKind())) {
            return CustomItems.nameOf(Integer.parseInt(r.outputKey()));
        }
        return ingredientName(new Ingredient(r.outputKey(), 1));
    }
}