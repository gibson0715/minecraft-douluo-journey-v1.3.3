package com.douluo.ui;

import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtList;
import net.minecraft.nbt.NbtString;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * v1.3.0 自定义物品栈工厂：统一给模组创建的自定义雪球物品写入 CustomModelData 与名称/描述。
 * 数据包直接 give 的物品仍使用数据包内 NBT；模组发放的物品走这里，显示保持一致。
 */
public final class CustomItems {
    private CustomItems() {}

    public static final int CMD_GOLD = 2201;
    public static final int CMD_MANA_POTION = 2214;
    public static final int CMD_HEAL_POTION = 2215;
    public static final int CMD_ANTIDOTE = 2216;
    public static final int CMD_CRYSTAL = 2217;
    public static final int CMD_BONE_SHARD = 2218;
    public static final int CMD_BOLT = 2219;
    public static final int CMD_HERB_QILUO = 2220;
    public static final int CMD_XIUJIAN = 2301;
    public static final int CMD_LIANHUA = 2302;
    public static final int CMD_TANGLIAN = 2303;
    public static final int CMD_ZIJI = 2310;
    public static final int CMD_XUANYU = 2311;
    public static final int CMD_KONGHE = 2312;
    public static final int CMD_TOKEN = 2320;
    public static final int CMD_HERB_COMMON = 2330;
    public static final int CMD_HERB_BING = 2331;
    public static final int CMD_HERB_HUO = 2332;
    public static final int CMD_HERB_SHUIXIAN = 2333;
    public static final int CMD_HERB_WANGCHUAN = 2334;
    public static final int CMD_YINYE = 2335;
    public static final int CMD_PILL = 2336;
    // V1.4.1 7B：唐门冰火阴阳培育
    public static final int CMD_HERB_TABLET = 2340;
    public static final int CMD_HERB_SHUANGLIAN = 2341;
    public static final int CMD_HERB_YINZHI = 2342;
    public static final int CMD_HERB_SEED = 2343;
    public static final int CMD_BINGXIN_PILL = 2344;
    public static final int CMD_CHIYANG_PILL = 2345;
    public static final int CMD_YINYANG_POWDER = 2346;

    private record Info(String name, Formatting color, String lore) {}
    public static Info infoOf(int cmd) { return INFOS.get(cmd); }

    private static final Map<Integer, Info> INFOS = new HashMap<>();

    static {
        INFOS.put(CMD_GOLD, new Info("金魂币", Formatting.GOLD, "斗罗大陆通用货币，可在商人与工坊使用"));
        INFOS.put(CMD_MANA_POTION, new Info("魂力药剂", Formatting.AQUA, "右键使用：回复魂力"));
        INFOS.put(CMD_HEAL_POTION, new Info("疗伤药", Formatting.RED, "右键使用：快速回复生命"));
        INFOS.put(CMD_ANTIDOTE, new Info("解毒剂", Formatting.GREEN, "右键使用：解除中毒状态"));
        INFOS.put(CMD_CRYSTAL, new Info("魂环结晶", Formatting.AQUA, "魂环凝聚的结晶，锻造与炼药的高级材料"));
        INFOS.put(CMD_BONE_SHARD, new Info("魂骨碎片", Formatting.GOLD, "五枚右键可融合为魂骨匣（随机开出百年~百万年魂骨）"));
        INFOS.put(CMD_BOLT, new Info("唐门·诸葛神弩箭匣", Formatting.GREEN, "右键连发诸葛神弩 · 可用锻造台制作"));
        INFOS.put(CMD_HERB_QILUO, new Info("仙草·绮罗郁金香", Formatting.LIGHT_PURPLE,
                "首次炼化：永久最大生命 +0.5|之后可作炼药珍材"));
        INFOS.put(CMD_XIUJIAN, new Info("唐门·袖箭匣", Formatting.GREEN, "右键射出袖箭，造成穿刺伤害"));
        INFOS.put(CMD_LIANHUA, new Info("唐门·暴雨梨花针", Formatting.DARK_AQUA, "右键释放针雨，范围伤害并淬毒"));
        INFOS.put(CMD_TANGLIAN, new Info("唐门·佛怒唐莲", Formatting.RED, "右键引爆唐莲，大范围高额伤害（不破坏方块）"));
        INFOS.put(CMD_ZIJI, new Info("唐门绝学·紫极魔瞳", Formatting.DARK_PURPLE, "右键研习：永久气运 +1.0，并常驻夜视"));
        INFOS.put(CMD_XUANYU, new Info("唐门绝学·玄玉手", Formatting.DARK_PURPLE, "右键研习：永久护甲韧性 +1.0、攻击伤害 +0.5"));
        INFOS.put(CMD_KONGHE, new Info("唐门绝学·控鹤擒龙", Formatting.DARK_PURPLE, "右键研习：永久击退抗性 +8%、移动速度 +1%"));
        INFOS.put(CMD_TOKEN, new Info("唐门·秘境令", Formatting.YELLOW, "右键传送至唐门秘境（不消耗）"));
        INFOS.put(CMD_HERB_COMMON, new Info("普通药草", Formatting.GREEN, "冰火两仪眼药园采集的炼药基础材料"));
        INFOS.put(CMD_HERB_BING, new Info("仙草·八角玄冰草", Formatting.AQUA, "首次炼化：永久护甲 +1"));
        INFOS.put(CMD_HERB_HUO, new Info("仙草·烈火杏娇疏", Formatting.RED, "首次炼化：永久攻击伤害 +0.5"));
        INFOS.put(CMD_HERB_SHUIXIAN, new Info("仙草·水仙玉肌骨", Formatting.WHITE, "首次炼化：永久移动速度 +1.5%"));
        INFOS.put(CMD_HERB_WANGCHUAN, new Info("仙草·望穿秋水露", Formatting.DARK_AQUA, "首次炼化：永久最大生命 +1"));
        INFOS.put(CMD_YINYE, new Info("冰火灵液", Formatting.AQUA, "冰火两仪眼凝聚的炼药核心材料"));
        INFOS.put(CMD_PILL, new Info("冰火玉露丸", Formatting.GOLD, "右键服用：回复生命并获再生、伤害吸收"));
        INFOS.put(CMD_HERB_TABLET, new Info("唐门·药圃玉简", Formatting.GOLD, "右键打开冰火阴阳药圃：育种·调温·杂交·订单·图鉴"));
        INFOS.put(CMD_HERB_SHUANGLIAN, new Info("仙草·冰火双生莲", Formatting.LIGHT_PURPLE, "冰火杂交所得。右键服用：回满生命，获得力量与抗性提升"));
        INFOS.put(CMD_HERB_YINZHI, new Info("仙草·九叶阴阳芝", Formatting.LIGHT_PURPLE, "阴阳培育所得。右键服用：回复生命与魂力，获得抗性与伤害吸收"));
        INFOS.put(CMD_HERB_SEED, new Info("冰火灵种", Formatting.GREEN, "药圃播种所需；在 /douluo_herb 菜单中种入冰/火/阴阳药田"));
        INFOS.put(CMD_BINGXIN_PILL, new Info("冰心回魂丹", Formatting.AQUA, "右键服用：回复 40% 生命，获得抗性提升与防火"));
        INFOS.put(CMD_CHIYANG_PILL, new Info("赤阳淬体丹", Formatting.RED, "右键服用：获得力量、速度与再生"));
        INFOS.put(CMD_YINYANG_POWDER, new Info("阴阳洗练散", Formatting.GOLD, "右键服用：获得高额伤害吸收、净化负面效果并持续回复"));
        for (int t = 1; t <= SoulToolData.TIERS; t++) {
            INFOS.put(SoulToolData.cmdOfTier(t), new Info(SoulToolData.nameOfTier(t), SoulToolData.COLORS[t - 1],
                    "魂导器 · 存储空间 +" + SoulToolData.capacityOfTier(t) + " 格|" + SoulToolData.descOfTier(t)
                            + "|在背包界面（E）左键魂导器槽位安装"));
        }
        for (int q = 1; q <= SoulBoneData.QUALITY_TIERS; q++) {
            INFOS.put(SoulBoneData.CMD_BOX_BASE + q - 1, new Info(SoulBoneData.QUALITY_NAMES[q - 1] + "魂骨匣", Formatting.GOLD,
                    "右键开启：随机获得一块" + SoulBoneData.QUALITY_NAMES[q - 1] + "年份六部位魂骨"));
        }
        // v1.3.2：5 碎片融合出的未定品阶魂骨匣
        INFOS.put(SoulBoneData.CMD_BOX_RANDOM, new Info("魂骨匣", Formatting.GOLD,
                "右键开启：随机获得一块魂骨|百年 40% · 千年 30% · 万年 15% · 十万年 10% · 百万年 5%"));
    }

    public static String nameOf(int cmd) {
        if (SoulBoneData.isBoneCmd(cmd)) {
            return "魂骨";
        }
        Info info = INFOS.get(cmd);
        return info == null ? "神秘物品" : info.name();
    }

    public static boolean isKnown(int cmd) {
        return INFOS.containsKey(cmd) || SoulBoneData.isBoneCmd(cmd);
    }

    /** 模组在 UseItemCallback 中接管（阻止投掷雪球、转由服务端逻辑处理）的 CMD 列表。 */
    public static boolean isModHandled(int cmd) {
        if (SoulBoneData.isBoneCmd(cmd) || SoulBoneData.isBoxCmd(cmd) || cmd == SoulBoneData.CMD_BOX_RANDOM) {
            return true;
        }
        return cmd == CMD_BONE_SHARD || cmd == SoulBoneData.CMD_LEGACY_BONE
                || cmd == CMD_HERB_QILUO || cmd == CMD_HERB_BING || cmd == CMD_HERB_HUO
                || cmd == CMD_HERB_SHUIXIAN || cmd == CMD_HERB_WANGCHUAN || cmd == CMD_PILL
                || cmd == CMD_XIUJIAN || cmd == CMD_LIANHUA || cmd == CMD_TANGLIAN
                || cmd == CMD_ZIJI || cmd == CMD_XUANYU || cmd == CMD_KONGHE || cmd == CMD_TOKEN
                || cmd == CMD_HERB_TABLET || cmd == CMD_HERB_SHUANGLIAN || cmd == CMD_HERB_YINZHI
                || cmd == CMD_BINGXIN_PILL || cmd == CMD_CHIYANG_PILL || cmd == CMD_YINYANG_POWDER
                || SoulToolData.tierOfCmd(cmd) > 0;
    }

    public static ItemStack makeStack(int cmd, int count) {
        return makeBoneOrItem(cmd, count, 0, 0, 0);
    }

    public static ItemStack makeBone(int part, int quality, int attr) {
        return makeBoneOrItem(SoulBoneData.boneCmd(part, quality), 1, part, quality, attr);
    }

    public static ItemStack makeBoneOrItem(int cmd, int count, int part, int quality, int attr) {
        ItemStack stack = new ItemStack(Items.SNOWBALL, Math.max(1, count));
        NbtCompound nbt = stack.getOrCreateNbt();
        nbt.putInt("CustomModelData", cmd);
        String name;
        Formatting color;
        String[] lore;
        if (SoulBoneData.isBoneCmd(cmd)) {
            part = SoulBoneData.clampPart(part);
            quality = SoulBoneData.clampQ(quality);
            attr = Math.floorMod(attr, SoulBoneData.ATTR_COUNT);
            name = SoulBoneData.boneName(part, quality, attr);
            color = Formatting.GOLD;
            nbt.putInt("dl_sb_part", part);
            nbt.putInt("dl_sb_q", quality);
            nbt.putInt("dl_sb_attr", attr);
            List<String> lines = SoulBoneData.describeBonus(part, quality, attr);
            lore = new String[lines.size() + 2];
            lore[0] = "部位：" + SoulBoneData.PART_NAMES[part] + " · 年份：" + SoulBoneData.QUALITY_NAMES[quality - 1];
            for (int i = 0; i < lines.size(); i++) {
                lore[i + 1] = lines.get(i);
            }
            lore[lore.length - 1] = "右键吸收 · 魂骨技：" + SoulBoneData.skillName(part);
        } else {
            Info info = INFOS.get(cmd);
            if (info == null) {
                name = "神秘物品";
                color = Formatting.GRAY;
                lore = new String[]{"唐门秘境中的未知物品"};
            } else {
                name = info.name();
                color = info.color();
                lore = info.lore().split("\\|");
            }
        }
        NbtCompound display = nbt.contains("display") ? nbt.getCompound("display") : new NbtCompound();
        display.putString("Name", Text.Serializer.toJson(Text.literal(name).formatted(color)));
        NbtList loreList = new NbtList();
        for (String line : lore) {
            loreList.add(NbtString.of(Text.Serializer.toJson(Text.literal(line).formatted(Formatting.GRAY))));
        }
        display.put("Lore", loreList);
        nbt.put("display", display);
        return stack;
    }

    public static int cmdOf(ItemStack stack) {
        if (stack == null || stack.isEmpty() || !stack.hasNbt()) {
            return 0;
        }
        NbtCompound nbt = stack.getNbt();
        return nbt != null && nbt.contains("CustomModelData") ? nbt.getInt("CustomModelData") : 0;
    }
}