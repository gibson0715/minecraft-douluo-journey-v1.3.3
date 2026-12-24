package com.douluo.ui;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * V1.3.0 旧城商队兑换数据：把旧版 16 位村民商人的金魂币交易（药剂、悬赏令等）
 * 原样迁入新商城（金币栏扣款）。出售物品使用原版村民 Offers 的完整 NBT，保证与数据包物品一致。
 * 注：旧「魂导器·储物戒」下架（魂导器统一由魂导器阁出售）；魂环结晶/魂骨碎片只在万宝商会材料商城出售。
 * V1.3.2：按「挑战令牌方案 B」删除 12 种在售 Boss 挑战令（Boss 统一由各城 NPC 对话开启独立 Boss 战场）。
 */
public final class ShopLegacyData {
    private ShopLegacyData() {}

    public record Entry(String name, String desc, int price, String snbt, int count) {}

    private static final List<Entry> ENTRIES = new ArrayList<>();

    private static void add(String name, String desc, int price, String snbt, int count) {
        ENTRIES.add(new Entry(name, desc, price, snbt, count));
    }

    static {
        add("武魂觉醒石", "武魂觉醒石：可重新觉醒武魂。旧城商队保留兑换。", 5, "{id:\"minecraft:snowball\",Count:1b,tag:{CustomModelData:2210,display:{Name:'{\"text\":\"武魂觉醒石\",\"italic\":false,\"color\":\"aqua\"}',Lore:['{\"text\":\"右键使用：选择武魂方向后随机觉醒\",\"italic\":false,\"color\":\"gray\"}','{\"text\":\"出生地：圣魂村\",\"italic\":false,\"color\":\"gray\"}']}}}", 1);
        add("魂师徽章", "魂师徽章：魂师身份的信物。", 4, "{id:\"minecraft:snowball\",Count:1b,tag:{CustomModelData:2211,display:{Name:'{\"text\":\"魂师徽章\",\"italic\":false,\"color\":\"gold\"}',Lore:['{\"text\":\"右键：快速修炼，提升魂力\",\"italic\":false,\"color\":\"gray\"}','{\"text\":\"按 C：打开魂师面板\",\"italic\":false,\"color\":\"gray\"}']}}}", 1);
        add("魂力药剂", "魂力药剂：饮用后回复魂力。", 5, "{id:\"minecraft:snowball\",Count:1b,tag:{CustomModelData:2214,display:{Name:'{\"text\":\"魂力药剂\",\"italic\":false,\"color\":\"aqua\"}',Lore:['{\"text\":\"右键饮下：获得 10 点修为（受魂环等级上限限制）\",\"italic\":false,\"color\":\"gray\"}']}}}", 1);
        add("疗伤药", "疗伤药：快速回复生命。（每份 2 件）", 2, "{id:\"minecraft:snowball\",Count:2b,tag:{CustomModelData:2215,display:{Name:'{\"text\":\"疗伤药\",\"italic\":false,\"color\":\"red\"}',Lore:['{\"text\":\"右键饮下：恢复大量生命并清除中毒与凋零\",\"italic\":false,\"color\":\"gray\"}']}}}", 2);
        add("解毒剂", "解毒剂：解除中毒状态。（每份 2 件）", 2, "{id:\"minecraft:snowball\",Count:2b,tag:{CustomModelData:2216,display:{Name:'{\"text\":\"解毒剂\",\"italic\":false,\"color\":\"green\"}',Lore:['{\"text\":\"右键饮下：清除中毒、反胃与虚弱，并获得短暂再生\",\"italic\":false,\"color\":\"gray\"}']}}}", 2);
        add("唐门·诸葛神弩箭匣", "唐门·诸葛神弩箭匣：右键连发，唐门基础暗器。（每份 8 件）", 4, "{id:\"minecraft:snowball\",Count:8b,tag:{CustomModelData:2219,display:{Name:'{\"text\":\"唐门·诸葛神弩箭匣\",\"italic\":false,\"color\":\"dark_gray\"}',Lore:['{\"text\":\"右键投掷：唐门暗器，迅捷无声\",\"italic\":false,\"color\":\"gray\"}']}}}", 8);
        add("仙草·绮罗郁金香", "仙草·绮罗郁金香：首次炼化永久提升最大生命。", 60, "{id:\"minecraft:snowball\",Count:1b,tag:{CustomModelData:2220,display:{Name:'{\"text\":\"仙草·绮罗郁金香\",\"italic\":false,\"color\":\"light_purple\"}',Lore:['{\"text\":\"冰火两仪眼孕育的仙品药草\",\"italic\":false,\"color\":\"gray\"}','{\"text\":\"右键服用：获得 30 点修为与护盾\",\"italic\":false,\"color\":\"gray\"}']}}}", 1);
        add("悬赏令", "悬赏令：可在悬赏处接取悬赏任务。", 2, "{id:\"minecraft:snowball\",Count:1b,tag:{CustomModelData:2221,display:{Name:'{\"text\":\"悬赏令\",\"italic\":false,\"color\":\"gold\"}',Lore:['{\"text\":\"右键接取悬赏：讨伐指定数量的敌人\",\"italic\":false,\"color\":\"gray\"}','{\"text\":\"完成后自动发放魂币与魂环结晶\",\"italic\":false,\"color\":\"gray\"}']}}}", 1);
    }

    public static List<Entry> all() {
        return Collections.unmodifiableList(ENTRIES);
    }
}