package com.douluo.ui;

import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.StringNbtReader;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * V1.3.0 商城数据（客户端界面与服务端购买共用）。
 * 两个商人：mats（万宝商会·材料商人）、tools（魂导器阁·魂导器商人）。
 */
public final class ShopData {
    private ShopData() {}

    public static final String SHOP_MATS = "mats";
    public static final String SHOP_TOOLS = "tools";
    public static final String SHOP_LEGACY = "legacy";
    public static final int MAX_QTY = 9999;

    public record Goods(int id, String shop, String name, String desc, int price, String kind, String key, int count) {}

    private static final List<Goods> GOODS = new ArrayList<>();

    private static void item(String shop, String name, String desc, int price, String itemId) {
        GOODS.add(new Goods(GOODS.size() + 1, shop, name, desc, price, "item", itemId, 1));
    }

    private static void cmd(String shop, String name, String desc, int price, int cmdId) {
        GOODS.add(new Goods(GOODS.size() + 1, shop, name, desc, price, "cmd", String.valueOf(cmdId), 1));
    }

    private static void nbt(String shop, String name, String desc, int price, String snbt, int count) {
        GOODS.add(new Goods(GOODS.size() + 1, shop, name, desc, price, "nbt", snbt, Math.max(1, count)));
    }

    static {
        // ---------- 材料商店 ----------
        item(SHOP_MATS, "木棍", "最基础的制作材料，武器、工具与唐门机关都离不开它。", 2, "minecraft:stick");
        item(SHOP_MATS, "线", "蛛丝或棉线，可用于弓弦、鱼竿与暗器机关。", 3, "minecraft:string");
        item(SHOP_MATS, "羽毛", "轻盈的羽片，可制作箭矢与羽饰。", 2, "minecraft:feather");
        item(SHOP_MATS, "皮革", "鞣制好的兽皮，可制作皮革护具与各类装具。", 6, "minecraft:leather");
        item(SHOP_MATS, "煤炭", "燃料与火药的原料，炼药和锻造都需要。", 3, "minecraft:coal");
        item(SHOP_MATS, "铁锭", "最常用的金属材料，可打造工具、武器与护甲。", 8, "minecraft:iron_ingot");
        item(SHOP_MATS, "铜锭", "延展性良好的金属，用于机关与装饰。", 5, "minecraft:copper_ingot");
        item(SHOP_MATS, "金锭", "贵金属，高阶魂导器与饰件的必要材料。", 16, "minecraft:gold_ingot");
        item(SHOP_MATS, "红石粉", "蕴含魂力波动的矿物粉末，用于机关、药引与红石回路。", 5, "minecraft:redstone");
        item(SHOP_MATS, "青金石", "深蓝色的矿石，常用于附魔与纹饰。", 6, "minecraft:lapis_lazuli");
        item(SHOP_MATS, "下界石英", "来自下界的白色晶体，可用于精密的魂导元件。", 8, "minecraft:quartz");
        item(SHOP_MATS, "钻石", "坚硬而稀有的宝石，高阶武器与防具的核心材料。", 35, "minecraft:diamond");
        item(SHOP_MATS, "绿宝石", "珍贵的宝石，可用于交易与制作。", 12, "minecraft:emerald");
        item(SHOP_MATS, "黑曜石", "火山熔岩凝成的黑色晶体，可制作传送门框架与炼药台。", 10, "minecraft:obsidian");
        item(SHOP_MATS, "铁块", "九枚铁锭压成的铁块，适合大量储存与建筑。", 70, "minecraft:iron_block");
        item(SHOP_MATS, "金块", "九枚金锭压成的金块，魂导器工匠常整块采购。", 140, "minecraft:gold_block");
        item(SHOP_MATS, "钻石块", "九枚钻石压成的钻石块，价值不菲。", 300, "minecraft:diamond_block");
        cmd(SHOP_MATS, "普通药草", "冰火两仪眼常见的炼药辅材，唐门工坊炼药所需。", 20, CustomItems.CMD_HERB_COMMON);
        cmd(SHOP_MATS, "冰火灵液", "冰火两仪眼凝聚的炼药核心材料。", 35, CustomItems.CMD_YINYE);
        cmd(SHOP_MATS, "魂环结晶", "魂环凝聚的结晶，锻造魂骨匣与高阶暗器的高级材料。", 60, CustomItems.CMD_CRYSTAL);
        cmd(SHOP_MATS, "魂骨碎片", "魂骨残片，五枚右键可融合为魂骨匣（随机开出百年~百万年魂骨）。", 90, CustomItems.CMD_BONE_SHARD);

        // ---------- 魂导器阁 ----------
        for (int t = 1; t <= SoulToolData.TIERS; t++) {
            cmd(SHOP_TOOLS, SoulToolData.nameOfTier(t),
                    "空间存储型魂导器：安装后增加 +" + SoulToolData.capacityOfTier(t) + " 格存储空间。"
                            + SoulToolData.descOfTier(t) + "。",
                    SoulToolData.priceOfTier(t), SoulToolData.cmdOfTier(t));
        }

        // ---------- 旧城商队兑换处（原 16 位村民商人的金魂币交易迁入） ----------
        for (ShopLegacyData.Entry e : ShopLegacyData.all()) {
            nbt(SHOP_LEGACY, e.name(), e.desc(), e.price(), e.snbt(), e.count());
        }
    }

    public static List<Goods> all() {
        return Collections.unmodifiableList(GOODS);
    }

    public static List<Goods> byShop(String shop) {
        List<Goods> out = new ArrayList<>();
        for (Goods g : GOODS) {
            if (g.shop().equals(shop)) out.add(g);
        }
        return out;
    }

    public static Goods find(int id) {
        for (Goods g : GOODS) {
            if (g.id() == id) return g;
        }
        return null;
    }

    public static String shopName(String shop) {
        if (SHOP_TOOLS.equals(shop)) return "魂导器阁";
        if (SHOP_LEGACY.equals(shop)) return "旧城商队兑换处";
        return "万宝商会";
    }

    public static String shopNpcName(String shop) {
        if (SHOP_TOOLS.equals(shop)) return "星罗城·魂导器阁主 墨衡";
        if (SHOP_LEGACY.equals(shop)) return "各城商队 · 兑换处";
        return "天斗城·万宝商会掌柜 钱通";
    }

    public static boolean isValidShop(String shop) {
        return SHOP_MATS.equals(shop) || SHOP_TOOLS.equals(shop) || SHOP_LEGACY.equals(shop);
    }

    public static int indexOf(Goods g) {
        return GOODS.indexOf(g);
    }

    public static ItemStack previewStack(Goods g) {
        if (g == null) return ItemStack.EMPTY;
        if ("cmd".equals(g.kind())) {
            return CustomItems.makeStack(Integer.parseInt(g.key()), 1);
        }
        if ("nbt".equals(g.kind())) {
            try {
                ItemStack st = ItemStack.fromNbt(StringNbtReader.parse(g.key()));
                if (!st.isEmpty()) st.setCount(1);
                return st;
            } catch (Throwable t) {
                return ItemStack.EMPTY;
            }
        }
        Identifier id = Identifier.tryParse(g.key());
        if (id == null) return ItemStack.EMPTY;
        Item item = Registries.ITEM.get(id);
        return new ItemStack(item, 1);
    }
}