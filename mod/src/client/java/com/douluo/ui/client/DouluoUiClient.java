package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.QuestGuideData;
import com.douluo.ui.ShopData;
import com.douluo.ui.SoulBoneData;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.GameMenuScreen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;

import java.util.Locale;

/**
 * Client side entry: keybindings, HUD (mana bar + bottom-left status), left skill sidebar and panel hotkey.
 */
public class DouluoUiClient implements ClientModInitializer {
    public static KeyBinding KEY_PANEL;
    public static KeyBinding KEY_SKILL1;
    public static KeyBinding KEY_SKILL2;
    public static KeyBinding KEY_SKILL3;
    public static KeyBinding KEY_SKILL4;
    public static KeyBinding KEY_SKILL5;
    public static KeyBinding KEY_SKILL6;
    public static KeyBinding KEY_SKILL7;
    public static KeyBinding KEY_SKILL8;
    public static KeyBinding KEY_SKILL9;
    public static KeyBinding KEY_SKILL10;
    public static KeyBinding KEY_WHEEL;
    public static KeyBinding KEY_WUHUN;
    /** v21：重新打开最近一次对话/菜单 UI（按 ESC 误关后可再开） */
    public static KeyBinding KEY_DIALOG;
    /** v37：显示/隐藏左上角任务指引 HUD */
    public static KeyBinding KEY_QUEST;
    /** v1.3.1：长按呼出魂骨技侧栏、滚轮选择部位、松开释放（默认 B，可改键） */
    public static KeyBinding KEY_SOULBONE;
    /** v1.3.3 第三批：在副本维度按 L 打开「离开副本」二次确认界面（默认 L，可改键） */
    public static KeyBinding KEY_LEAVE;
    public static KeyBinding KEY_PICKUP;
    private static boolean absorbGod;
    private static int absorbRemainTicks,absorbTotalTicks=1,absorbTier,absorbYear;
    public static boolean tryPickupOnUse(net.minecraft.entity.Entity direct){return LooseRings.pickup(direct);}
    private static boolean leaveHeld = false;
    private static boolean dialogHeld = false;
    private static boolean questHeld = false;
    private static boolean soulboneHeld = false;
    private static boolean soulboneOpen = false;
    private static long soulbonePressMs = 0L;
    private static int soulboneSelection = 0;
    private static double soulboneScrollAccum = 0.0;
    private static final int SOULBONE_SLOT_COUNT = SoulBoneData.PART_COUNT;
    /** v21：最近一次由服务端 DialogBridge 发来的整段对话内容，供 J 键重开 */
    public static java.util.List<Text> lastDialogLines = null;

    public static final String[] WUHUN_NAMES = {
            "未觉醒", "昊天锤", "蓝电霸王龙", "邪火凤凰", "白虎", "七杀剑", "六翼天使", "蓝银皇",
            "碧磷蛇皇", "幽冥灵猫", "奇茸通天菊", "死亡蛛皇", "鬼魅", "七宝琉璃塔", "九心海棠", "香肠", "柔骨兔"
    };

    public static final String[] REALM_NAMES = {
            "魂士", "魂师", "大魂师", "魂尊", "魂宗", "魂王", "魂帝", "魂圣", "魂斗罗", "封号斗罗"
    };

    /** v29：16 武魂 × 10 个魂技（1~4 为原有魂技，5~10 依次为原著后续魂技与原创补全）。 */
    public static final String[][] SKILL_NAMES = {
            {"泰坦之锤", "昊天护体", "乱披风锤法", "大须弥锤·炸环", "震地波", "昊天九绝", "器魂真身·昊天真身", "大须弥锤·碎星", "昊天九绝·破天", "神技·一锤定乾坤"},
            {"雷霆龙爪", "雷霆万钧", "龙之怒", "雷龙覆甲", "雷霆龙首", "雷龙吐息", "雷龙真身·雷翼风暴", "蓝电神雷劫", "雷龙灭世", "神技·九天雷罚"},
            {"凤凰火线", "凤凰啸天击", "浴火重生", "凤凰火环", "凤凰流星雨", "凤凰穿云击", "凤凰真身·凤翼天翔", "十首火凤凰", "凤凰领域", "神技·浴火涅槃·焚天"},
            {"白虎烈光波", "白虎护身障", "白虎金刚变", "白虎流星雨", "白虎魔神变", "白虎破灭杀", "白虎真身", "白虎领域", "白虎裂天啸", "神技·白虎镇天吼"},
            {"七杀剑斩", "剑气纵横", "七杀剑意", "七杀剑阵", "威震四方", "万剑归宗", "七杀真身", "移山填海", "神魔两斩", "神技·人剑合一·七杀领域"},
            {"圣光斩", "天使之翼", "圣光普照", "天使圣铠", "神圣之剑", "天使咆哮", "天使真身·圣翼虚像", "天使领域", "六翼审判", "神技·天使神装·圣裁"},
            {"蓝银缠绕", "蓝银囚笼", "蓝银霸王枪", "蓝银藤网", "蓝银突刺阵", "蓝银邪魔镜之灭", "蓝银真身·虎鲸魔之摄", "蓝银天青龙之魂", "蓝银青龙缠之韧", "神技·蓝银领域·森罗万象"},
            {"毒牙噬咬", "碧磷毒雾", "蛇皇威慑", "蛇皇毒环", "蛇蟒天罡盾", "碧磷迷阵", "蛇皇真身·紫毒潮", "时光凝固", "碧磷神光", "神技·毒雾领域·万毒归墟"},
            {"幽冥突刺", "幽冥百爪", "幽冥裂空斩", "幽冥残像", "幽冥影分身", "幽冥影相连", "灵猫真身·幽冥附体", "幽冥千影·鬼步", "幽冥九命绝杀", "神技·幽冥白虎·裂空"},
            {"奇茸飞针", "通天护体", "金蕊花阵", "金菊绽放", "寒英之聚", "金蕊泛流霞", "奇茸真身·流光万丈", "菊花残满地伤", "两极静止领域", "神技·万华天裁"},
            {"蛛丝束缚", "死亡毒刺", "死亡领域", "蛛皇甲胄", "死亡毒雾", "死亡猎杀", "蛛皇真身·嗜血蛛刺", "蛛皇分身", "不死之身", "神技·罗刹魔镰·修罗审判"},
            {"鬼影爪", "魅影迷踪", "怨灵冲击", "暗影帷幕", "巨变鬼手", "鬼门关", "鬼魅真身·黑影地潭手", "魑魅魍魉", "地狱魍魉", "神技·黑狱鬼甲·万鬼朝宗"},
            {"力量增幅", "速度增幅", "防御增幅", "琉璃护阵", "攻击增幅·五曰攻", "属性增幅·六曰增", "琉璃塔真身", "九宝神光护体", "九宝无敌神光", "神技·七宝领域·七宝神辉"},
            {"海棠花雨", "九心回春", "海棠净化", "海棠花幕", "海棠守护", "镜花水月", "海棠真身·落英缤纷", "九心轮回·涅槃花海", "九心领域·万花朝圣", "神技·九心海棠·长生渡"},
            {"恢复大香肠", "解毒大香肠", "亢奋大香肠", "极品香肠盛宴", "急速飞行蘑菇肠", "超越极限墨绿肠", "食神真身·复制镜像肠", "坚挺金苍蝇", "多一半钻石肠", "神技·食神盛宴·水晶毛虫肠"},
            {"腰弓", "魅惑", "八段摔", "柔骨回旋", "瞬移", "无敌金身", "柔骨真身·柔骨锁", "虚无·爆杀八段摔", "九天之月", "神技·金丝魔网·月华天牢"}
    };

    public static final String[] WUHUN_DESC = {
            "尚未觉醒武魂", "天下第一强攻武魂，一锤破万法。", "上三宗蓝电霸王龙家族传承武魂，龙威伴雷霆而降。",
            "百鸟之王凤凰的邪火变异，焚尽万物亦可浴火重生。", "星罗皇室传承武魂，攻守兼备的百兽之王。",
            "剑斗罗尘心之武魂，七杀剑出，天下无双。", "武魂殿至尊传承武魂，神圣之光普照寰宇。",
            "蓝银草中的皇者，生生不息，缠绕囚困。", "毒斗罗独孤博的碧磷蛇皇，碧磷毒雾无孔不入。",
            "朱竹清的敏攻武魂，如幽冥鬼影般来去无踪。", "菊斗罗月关的仙品武魂，金蕊飞针，刚柔并济。",
            "教皇比比东的第一武魂，蛛网、毒刺与死亡领域。", "鬼斗罗鬼魅的武魂，来无形去无踪，防不胜防。",
            "七宝琉璃宗传承武魂，天下第一辅助系武魂。", "天下第一治愈系武魂，九心海棠，花开九心。",
            "食物系武魂，奥斯卡的恢复香肠、解毒香肠与亢奋香肠。", "小舞的柔骨兔武魂，柔若无骨，迅捷灵动。"
    };

    /** 武魂召唤方式在面板中的类型说明（v15：G 键一键召唤/变身，不再有武魂印记）。 */
    public static final String[] WEAPON_KIND = {
            "", "器武魂 · G 召唤手持武器", "兽武魂 · G 变身武魂", "兽武魂 · G 变身武魂", "兽武魂 · G 变身武魂",
            "器武魂 · G 召唤手持武器", "兽武魂 · G 变身武魂", "辅助系 · G 变身武魂", "兽武魂 · G 变身武魂",
            "兽武魂 · G 变身武魂", "辅助系 · G 变身武魂", "兽武魂 · G 变身武魂", "兽武魂 · G 变身武魂",
            "辅助系 · G 变身武魂", "辅助系 · G 变身武魂", "辅助系 · G 变身武魂", "兽武魂 · G 变身武魂"
    };

    /** Mana cost for skill slot 1..10, mirrors dl_data.py SKILL_MANA_COST. */

    private static boolean wheelHeld = false;
    private static boolean wheelOpen = false;
    private static long wheelPressMs = 0L;
    private static int wheelSelection = 1;
    private static double wheelScrollAccum = 0.0;
    /** v29：10 个魂技栏位全部开放（1~9 需对应魂环，第 10 槽为神赐环归位后解锁的神技）。 */
    private static final int WHEEL_SLOT_COUNT = 10;
    private static final int ACTIVE_SKILL_SLOTS = 10;
    private static final int[] SIDEBAR_ACCENTS = {
            0xFFE06C75, 0xFFFFA657, 0xFF56B6C2, 0xFFC678DD, 0xFFE5C07B, 0xFF61AFEF,
            0xFF98C379, 0xFF56B6C2, 0xFFB56AE0, 0xFFFFD866
    };
    private static long lastPanelCloseMs = 0L;
    private static int lastHotbarSlot = -1;
    private static boolean panelHeld = false;
    private static boolean wuhunHeld = false;
    private static final boolean[] skillHeld = new boolean[10];

    // v38 性能：HUD 计分板数值缓存（每 120ms 刷新一次，不再每帧读 11 个计分板项并拼接字符串）
    private static long statusCacheAt = 0L;
    private static int stPower, stRealm, stWuhun, stAwakened, stRings;
    private static int stMana, stManaMax, stXtg, stExp, stExpNeed, stCap;
    private static int stGold, stTool;

    /** 某个魂技槽位解锁所需的魂环数（第十槽还须神赐环归位，其余等于槽位号）。 */
    public static int requiredRings(int slot) {
        return slot >= 10 ? 9 : slot;
    }
    static boolean skillUnlocked(MinecraftClient client,int slot,int rings) {
        return com.douluo.ui.CombatBook.unlocked(slot,rings,
                slot==7?ScoreUtil.get(client,"dl_ring7"):0,
                slot==10?ScoreUtil.get(client,"dl_god_skill"):0);
    }

    @Override
    public void onInitializeClient() {
        SceneDirector.init();
        PerfWatchdog.init();
        KEY_PANEL = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.panel", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_C, "key.categories.douluoui"));
        KEY_SKILL1 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill1", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_1, "key.categories.douluoui"));
        KEY_SKILL2 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill2", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_2, "key.categories.douluoui"));
        KEY_SKILL3 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill3", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_3, "key.categories.douluoui"));
        KEY_SKILL4 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill4", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_4, "key.categories.douluoui"));
        KEY_SKILL5 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill5", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_5, "key.categories.douluoui"));
        KEY_SKILL6 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill6", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_6, "key.categories.douluoui"));
        KEY_SKILL7 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill7", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_7, "key.categories.douluoui"));
        KEY_SKILL8 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill8", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_8, "key.categories.douluoui"));
        KEY_SKILL9 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill9", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_9, "key.categories.douluoui"));
        KEY_SKILL10 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill10", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_0, "key.categories.douluoui"));
        KEY_WHEEL = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.wheel", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_R, "key.categories.douluoui"));
        KEY_WUHUN = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.wuhun", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_G, "key.categories.douluoui"));
        KEY_DIALOG = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.dialog", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_J, "key.categories.douluoui"));
        KEY_QUEST = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.quest", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_K, "key.categories.douluoui"));
        KEY_SOULBONE = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.soulbone", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_B, "key.categories.douluoui"));
        KEY_PICKUP = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.pickup", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_COMMA, "key.categories.douluoui"));
        KEY_LEAVE = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.leave", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_L, "key.categories.douluoui"));

        ClientTickEvents.END_CLIENT_TICK.register(this::onEndTick);
        HudRenderCallback.EVENT.register(DouluoUiClient::renderOverlays);
        // v22：怪物/Boss 头顶血条 + 玩家伤害飘字
        MobOverlayRenderer.init();

        // 接收服务端同步的魂师数值（面板 / HUD / 魂技轮盘显示用）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.RING_ABSORB_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int remain;
                    final int total;
                    final int tier;
                    final int year;
                    final boolean god;
                    try {
                        remain = buf.readInt();
                        total = buf.readInt();
                        tier = buf.readInt();
                        year = buf.readInt();
                        god = buf.readBoolean();
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> {
                        absorbRemainTicks = Math.max(0, remain);
                        absorbTotalTicks = Math.max(1, total);
                        absorbTier = tier;
                        absorbYear = year;
                        absorbGod = god;
                    });
                });
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.STATS_CHANNEL,
                (client, handler, buf, responseSender) -> ScoreUtil.applySync(buf));
        // v21：接收服务端打包的“原聊天栏交互”整段内容，弹出 DialogScreen UI 面板
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.DIALOG_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    int n = buf.readInt();
                    java.util.List<Text> lines = new java.util.ArrayList<>();
                    for (int i = 0; i < n && buf.isReadable(); i++) {
                        try {
                            lines.add(Text.Serializer.fromJson(buf.readString(262144)));
                        } catch (Throwable ignored) {
                        }
                    }
                    lastDialogLines = lines;
                    client.execute(() -> {
                        if (client.player != null && !lines.isEmpty()) {
                            DialogScreen ds = new DialogScreen(lines);
                            // v27：数据包的「武魂觉醒」菜单 → 直接打开专属的卡片式觉醒界面
                            client.setScreen(ds.isAwakenMenu() ? new AwakenScreen() : ds);
                        }
                    });
                });
        // v26：接收服务端同步的“最近存活 Boss”（顶部固定 Boss 血条的实体 id + 名字）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.BOSS_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int bossId = buf.readInt();
                    final String bossName = buf.readString(96);
                    client.execute(() -> MobOverlayRenderer.setBoss(bossId, bossName));
                });
        // v32：接收服务端广播的全体玩家荣耀封号表（每 1 秒或变更时同步），用于头顶称号渲染 / 自身面板
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.HONOR_SYNC_CHANNEL,
                (client, handler, buf, responseSender) -> HonorTitleClient.applySync(buf));
        // v37：接收服务端同步的“当前唯一任务指引”（左上角小地图下方 HUD）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.QUEST_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final QuestGuideData guide;
                    try {
                        guide = QuestGuideData.read(buf);
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> QuestGuideHud.set(guide));
                });
        // v1.3.0：接收魂导器存储快照（档位 / 容量 / 物品列表）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.TOOL_SYNC_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int tier;
                    final int cap;
                    final net.minecraft.item.ItemStack[] slots;
                    try {
                        tier = buf.readInt();
                        if (tier > 0) {
                            cap = buf.readInt();
                            net.minecraft.nbt.NbtCompound root = buf.readNbt();
                            slots = new net.minecraft.item.ItemStack[Math.max(0, cap)];
                            for (int i = 0; i < slots.length; i++) slots[i] = net.minecraft.item.ItemStack.EMPTY;
                            if (root != null && root.contains("Items", 9)) {
                                net.minecraft.nbt.NbtList list = root.getList("Items", 10);
                                for (int i = 0; i < Math.min(slots.length, list.size()); i++) {
                                    try {
                                        net.minecraft.nbt.NbtCompound sc = list.getCompound(i);
                                        if (sc.contains("id")) {
                                            net.minecraft.item.ItemStack st = net.minecraft.item.ItemStack.fromNbt(sc);
                                            slots[i] = st == null ? net.minecraft.item.ItemStack.EMPTY : st;
                                        }
                                    } catch (Throwable ignored) {
                                    }
                                }
                            }
                        } else {
                            cap = 0;
                            slots = new net.minecraft.item.ItemStack[0];
                        }
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> {
                        SoulToolClientData.apply(tier, cap, slots);
                        if (tier <= 0) {
                            if (client.currentScreen instanceof SoulToolScreen) client.setScreen(null);
                        } else if (SoulToolClientData.wantOpen) {
                            SoulToolClientData.wantOpen = false;
                            client.setScreen(new SoulToolScreen());
                        } else if (client.currentScreen instanceof SoulToolScreen sts) {
                            sts.refreshFromData();
                        }
                    });
                });
        // v1.3.0：服务端通知打开商城界面（对话按钮 /douluo_shop mats|tools）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.SHOP_OPEN_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final String shopId;
                    try {
                        shopId = buf.readString(32);
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> client.setScreen(new ShopScreen(shopId)));
                });
        // v1.3.0：旧版 16 位原版村民商人（交易以金魂币物品结算）→ 自动改为打开新商城的「旧城商队兑换」页，
        // 商品与价格沿用旧交易（使用金币栏余额扣款），避免金币栏改革后原版交易界面无法付款。
        ScreenEvents.AFTER_INIT.register((client, screen, scaledWidth, scaledHeight) -> {
            if (screen instanceof net.minecraft.client.gui.screen.ingame.MerchantScreen) {
                client.execute(() -> {
                    if (client.currentScreen == screen) {
                        // 先按原版流程关闭村民交易容器（发送关闭包并还原玩家容器），再切到商城界面
                        screen.close();
                        client.setScreen(new ShopScreen(ShopData.SHOP_LEGACY));
                    }
                });
            }
            // v1.3.3 第三批：ESC 暂停菜单左上角增加可点击的「离开副本」按钮（仅副本维度）
            // 注意：Screen#addDrawableChild 为 protected，GameMenuScreen 不是本类子类，需通过反射调用
            if (screen instanceof GameMenuScreen gms && isInDungeonDimension(client)) {
                try {
                    ButtonWidget leaveBtn = ButtonWidget.builder(Text.literal("离开副本 [L]"),
                            b -> client.setScreen(new LeaveDungeonScreen()))
                            .dimensions(8, 8, 96, 20).build();
                    java.lang.reflect.Method addChild = net.minecraft.client.gui.screen.Screen.class
                            .getDeclaredMethod("addDrawableChild", net.minecraft.client.gui.Element.class);
                    addChild.setAccessible(true);
                    addChild.invoke(gms, leaveBtn);
                } catch (Throwable ignored) {
                }
            }
        });
        // v27：进服握手 —— 主动告诉服务端“本客户端装有 UI 模组”，
        // 服务端记录 UUID 后，对话框（DialogScreen / AwakenScreen）、觉醒抽奖、Boss 血条等下发不再依赖 canSend
        ClientPlayConnectionEvents.JOIN.register((handler, sender, client) -> {
            try {
                client.execute(() -> {
                    try {
                        net.minecraft.network.PacketByteBuf buf =
                                new net.minecraft.network.PacketByteBuf(io.netty.buffer.Unpooled.buffer());
                        buf.writeString("douluo-ui/1.10.0", 64);
                        ClientPlayNetworking.send(DouluoUiMod.UI_HELLO_CHANNEL, buf);
                    } catch (Throwable ignored) {
                    }
                });
            } catch (Throwable ignored) {
            }
        });
        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> {
            ScoreUtil.clearSync();
            statusCacheAt = 0L;
            lastDialogLines = null;
            MobOverlayRenderer.clearBoss();
            BossBgmManager.stop(client);
            HonorTitleClient.clear();
            QuestGuideHud.clear();
            SoulToolClientData.clear();
        });
    }

    /** 直接读取 GLFW 按键状态，避免自定义按键绑定在部分环境下 wasPressed 不触发。 */
    private static boolean isBindingDown(MinecraftClient client, KeyBinding binding) {
        if (client == null || client.getWindow() == null || binding == null) {
            return false;
        }
        InputUtil.Key key = InputUtil.fromTranslationKey(binding.getBoundKeyTranslationKey());
        long handle = client.getWindow().getHandle();
        if (key.getCategory() == InputUtil.Type.KEYSYM) {
            return InputUtil.isKeyPressed(handle, key.getCode());
        }
        if (key.getCategory() == InputUtil.Type.MOUSE) {
            return GLFW.glfwGetMouseButton(handle, key.getCode()) == GLFW.GLFW_PRESS;
        }
        return false;
    }

    private void onEndTick(MinecraftClient client) {
        if (client == null || client.getWindow() == null) {
            resetWheel();
            resetSoulBoneWheel();
            panelHeld = false;
            wuhunHeld = false;
            dialogHeld = false;
            questHeld = false;
            soulboneHeld = false;
            leaveHeld = false;
            java.util.Arrays.fill(skillHeld, false);
            return;
        }

        // 每 tick 直接轮询物理按键（C / 1-9 与 0 / R），不依赖 KeyBinding.wasPressed()。
        BossBgmManager.tick(client);
        boolean panelDown = isBindingDown(client, KEY_PANEL);
        boolean[] skillDown = {
                isBindingDown(client, KEY_SKILL1),
                isBindingDown(client, KEY_SKILL2),
                isBindingDown(client, KEY_SKILL3),
                isBindingDown(client, KEY_SKILL4),
                isBindingDown(client, KEY_SKILL5),
                isBindingDown(client, KEY_SKILL6),
                isBindingDown(client, KEY_SKILL7),
                isBindingDown(client, KEY_SKILL8),
                isBindingDown(client, KEY_SKILL9),
                isBindingDown(client, KEY_SKILL10)
        };
        boolean wheelDown = isBindingDown(client, KEY_WHEEL);
        boolean wuhunDown = isBindingDown(client, KEY_WUHUN);
        boolean dialogDown = isBindingDown(client, KEY_DIALOG);
        boolean questDown = isBindingDown(client, KEY_QUEST);
        boolean soulboneDown = isBindingDown(client, KEY_SOULBONE);
        boolean leaveDown = isBindingDown(client, KEY_LEAVE);
        LooseRings.key(client,KEY_PICKUP,!KEY_PICKUP.isUnbound() && isBindingDown(client,KEY_PICKUP));
        if(client.player==null || client.world==null)absorbRemainTicks=0;

        if (client.player == null || client.world == null) {
            resetWheel();
            resetSoulBoneWheel();
            wheelHeld = wheelDown;
            panelHeld = panelDown;
            wuhunHeld = wuhunDown;
            dialogHeld = dialogDown;
            questHeld = questDown;
            soulboneHeld = soulboneDown;
            leaveHeld = leaveDown;
            System.arraycopy(skillDown, 0, skillHeld, 0, ACTIVE_SKILL_SLOTS);
            lastHotbarSlot = -1;
            return;
        }

        boolean screenOpen = client.currentScreen != null;
        if (screenOpen) {
            resetWheel();
            resetSoulBoneWheel();
            wheelHeld = wheelDown;
            panelHeld = panelDown;
            wuhunHeld = wuhunDown;
            dialogHeld = dialogDown;
            questHeld = questDown;
            soulboneHeld = soulboneDown;
            leaveHeld = leaveDown;
            System.arraycopy(skillDown, 0, skillHeld, 0, ACTIVE_SKILL_SLOTS);
            lastHotbarSlot = client.player.getInventory().selectedSlot;
            return;
        }

        // v1.3.3 第三批：副本维度按 L 打开「离开副本」二次确认界面
        if (leaveDown && !leaveHeld && isInDungeonDimension(client)) {
            client.setScreen(new LeaveDungeonScreen());
        }
        leaveHeld = leaveDown;

        // v21 J 键：重新打开最近一次对话/菜单 UI（ESC 关掉后不用重新找 NPC）
        if (dialogDown && !dialogHeld && lastDialogLines != null && !lastDialogLines.isEmpty()) {
            client.setScreen(new DialogScreen(lastDialogLines));
        }
        dialogHeld = dialogDown;

        // v37 K 键：显示/隐藏左上角任务指引 HUD
        if (questDown && !questHeld) {
            QuestGuideHud.toggle(client);
        }
        questHeld = questDown;

        long now = System.currentTimeMillis();
        if (panelDown && !panelHeld && now - lastPanelCloseMs > 200L) {
            client.setScreen(new CultivatorScreen());
        }
        panelHeld = panelDown;

        // v15 G 键：一键召唤/收回武魂并自动开启魂环（非器武魂变为武魂本体，器武魂化为手持武器）
        if (wuhunDown && !wuhunHeld) {
            sendTrigger(31);
        }
        wuhunHeld = wuhunDown;

        boolean[] prevSkillHeld = skillHeld.clone();
        int curSlot = client.player.getInventory().selectedSlot;

        // v1.3.1 魂骨技侧栏：长按 B（≥60ms）呼出 6 部位侧栏，滚轮上下循环选择（或 1~6 直选），
        // 松开 B 释放选中部位的魂骨技；平时完全隐藏，不再单击直接释放造成重复触发。
        if (soulboneDown && !soulboneHeld) {
            soulboneHeld = true;
            soulboneOpen = false;
            soulboneSelection = defaultSoulBoneSelection(client);
            soulboneScrollAccum = 0.0;
            soulbonePressMs = now;
            if (wheelOpen || wheelHeld) {
                cancelWheel();
            }
        }
        if (soulboneHeld && soulboneDown) {
            if (!soulboneOpen && now - soulbonePressMs >= 60L) {
                soulboneOpen = true;
                soulboneScrollAccum = 0.0;
                if (wheelOpen || wheelHeld) {
                    cancelWheel();
                }
            }
            if (soulboneOpen) {
                for (int i = 0; i < SOULBONE_SLOT_COUNT; i++) {
                    if (skillDown[i] && !prevSkillHeld[i]) {
                        soulboneSelection = i;
                    }
                }
            }
        }
        if (soulboneHeld && !soulboneDown) {
            if (soulboneOpen) {
                int part = Math.max(0, Math.min(SOULBONE_SLOT_COUNT - 1, soulboneSelection));
                PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
                buf.writeInt(part);
                ClientPlayNetworking.send(DouluoUiMod.SOULBONE_CAST_CHANNEL, buf);
            }
            resetSoulBoneWheel();
        }

        // v14 魂技侧边栏：长按 R 60ms 在屏幕左侧呼出紧凑竖向 10 栏侧栏；
        // 保持按住 R 时用鼠标滚轮上下滚动选择，松开 R 释放选中的魂技；平时完全隐藏。
        if (wheelDown && !wheelHeld) {
            wheelHeld = true;
            wheelOpen = false;
            wheelSelection = 1;
            wheelScrollAccum = 0.0;
            wheelPressMs = now;
            if (soulboneOpen || soulboneHeld) {
                cancelSoulBoneWheel();
            }
        }
        if (wheelHeld && wheelDown) {
            if (!wheelOpen && now - wheelPressMs >= 60L) {
                wheelOpen = true;
                wheelScrollAccum = 0.0;
                if (soulboneOpen || soulboneHeld) {
                    cancelSoulBoneWheel();
                }
            }
            if (wheelOpen) {
                // 数字键 1~9 与 0 可直接指定对应栏位（边沿触发），滚轮为上下循环选择
                for (int i = 0; i < ACTIVE_SKILL_SLOTS; i++) {
                    if (skillDown[i] && !prevSkillHeld[i]) {
                        wheelSelection = i + 1;
                    }
                }
            }
        }
        if (wheelHeld && !wheelDown) {
            if (wheelOpen) {
                if (wheelSelection >= 1 && wheelSelection <= ACTIVE_SKILL_SLOTS) {
                    int need = requiredRings(wheelSelection);
                    if (skillUnlocked(client,wheelSelection,ScoreUtil.get(client,"dl_rings"))) {
                        castSkill(wheelSelection);
                    } else if (wheelSelection == 10) {
                        client.player.sendMessage(Text.literal("§c第十魂技需要九环圆满并完成神赐魂环吸收"), true);
                    } else {
                        client.player.sendMessage(Text.literal("§c尚未吸收第" + need + "魂环，无法释放该魂技"), true);
                    }
                }
            }
            resetWheel();
        }

        // 数字键 1-9 与 0 释放第 1~10 魂技（魂技/魂骨侧栏打开时仅用于直选，不释放魂技、不切快捷栏）
        boolean skillKeyEdge = false;
        for (int i = 0; i < ACTIVE_SKILL_SLOTS; i++) {
            if (skillDown[i] && !prevSkillHeld[i]) {
                if (!wheelOpen && !soulboneOpen) {
                    castSkill(i + 1);
                }
                skillKeyEdge = true;
            }
        }
        System.arraycopy(skillDown, 0, skillHeld, 0, ACTIVE_SKILL_SLOTS);
        if ((skillKeyEdge || wheelOpen || soulboneOpen)
                && lastHotbarSlot >= 0 && curSlot != lastHotbarSlot && curSlot >= 0 && curSlot <= 8) {
            client.player.getInventory().selectedSlot = lastHotbarSlot;
        }
        lastHotbarSlot = client.player.getInventory().selectedSlot;
    }

    private static int defaultSoulBoneSelection(MinecraftClient client) {
        int bestPart = 0;
        int bestQ = 0;
        for (int part = 0; part < SOULBONE_SLOT_COUNT; part++) {
            int q = ScoreUtil.get(client, "dl_sb_q" + part);
            if (q > bestQ) {
                bestQ = q;
                bestPart = part;
            }
        }
        return bestPart;
    }

    /** 由 MouseScrollMixin 在侧栏打开时调用：滚轮上滚选中上一栏、下滚选中下一栏，循环切换。 */
    public static void onMouseScroll(double vertical) {
        if (vertical == 0.0) {
            return;
        }
        double delta = Math.max(-3.0, Math.min(3.0, vertical));
        if (wheelOpen) {
            wheelScrollAccum += delta;
            while (wheelScrollAccum >= 1.0) {
                wheelSelection = wheelSelection <= 1 ? WHEEL_SLOT_COUNT : wheelSelection - 1;
                wheelScrollAccum -= 1.0;
            }
            while (wheelScrollAccum <= -1.0) {
                wheelSelection = wheelSelection >= WHEEL_SLOT_COUNT ? 1 : wheelSelection + 1;
                wheelScrollAccum += 1.0;
            }
            return;
        }
        if (soulboneOpen) {
            soulboneScrollAccum += delta;
            while (soulboneScrollAccum >= 1.0) {
                soulboneSelection = soulboneSelection <= 0 ? SOULBONE_SLOT_COUNT - 1 : soulboneSelection - 1;
                soulboneScrollAccum -= 1.0;
            }
            while (soulboneScrollAccum <= -1.0) {
                soulboneSelection = soulboneSelection >= SOULBONE_SLOT_COUNT - 1 ? 0 : soulboneSelection + 1;
                soulboneScrollAccum += 1.0;
            }
        }
    }

    private static void resetWheel() {
        wheelHeld = false;
        wheelOpen = false;
        wheelSelection = 1;
        wheelScrollAccum = 0.0;
    }

    /** 关闭 R 侧栏但保留按键按住状态，避免两轮盘互切时松键误解发。 */
    private static void cancelWheel() {
        wheelOpen = false;
        wheelSelection = 1;
        wheelScrollAccum = 0.0;
    }

    private static void resetSoulBoneWheel() {
        soulboneHeld = false;
        soulboneOpen = false;
        soulboneSelection = 0;
        soulboneScrollAccum = 0.0;
    }

    /** 关闭魂骨侧栏但保留 B 按住状态，松键时不释放。 */
    private static void cancelSoulBoneWheel() {
        soulboneOpen = false;
        soulboneScrollAccum = 0.0;
    }

    public static boolean isWheelOpen() {
        return wheelOpen;
    }

    /** v1.3.1 魂骨技侧栏是否打开（供 MouseScrollMixin 捕获滚轮）。 */
    public static boolean isSoulBoneWheelOpen() {
        return soulboneOpen;
    }

    public static void markPanelClosed() {
        lastPanelCloseMs = System.currentTimeMillis();
    }

    public static boolean isPanelKey(int keyCode) {
        if (KEY_PANEL == null) {
            return false;
        }
        return InputUtil.fromTranslationKey(KEY_PANEL.getBoundKeyTranslationKey()).getCode() == keyCode;
    }

    /** Maps a raw GLFW key code to the configured skill slot (1..10), or 0 if not a skill key. */
    public static int skillSlotForKey(int keyCode) {
        KeyBinding[] keys = {KEY_SKILL1, KEY_SKILL2, KEY_SKILL3, KEY_SKILL4, KEY_SKILL5,
                KEY_SKILL6, KEY_SKILL7, KEY_SKILL8, KEY_SKILL9, KEY_SKILL10};
        for (int i = 0; i < keys.length; i++) {
            if (keys[i] != null
                    && InputUtil.fromTranslationKey(keys[i].getBoundKeyTranslationKey()).getCode() == keyCode) {
                return i + 1;
            }
        }
        return 0;
    }

    /** Sends a /trigger command to the datapack without opening chat. */
    public static void sendTrigger(int value) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.player == null || client.player.networkHandler == null) {
            return;
        }
        client.player.networkHandler.sendChatCommand("trigger dl_trigger set " + value);
    }

    public static void castSkill(int slot) {
        if (slot < 1 || slot > ACTIVE_SKILL_SLOTS) {
            return;
        }
        // v29：1~4 槽仍为 41~44；5~10 槽对应数据包 dl_trigger 45~50
        MinecraftClient client=MinecraftClient.getInstance();
        if((slot==7 || slot==10) && client.player!=null && !skillUnlocked(client,slot,ScoreUtil.get(client,"dl_rings"))){
            client.player.sendMessage(Text.literal(slot==7?"§c武魂真身需先吸收第七魂环":"§c第十魂技需九环圆满并完成神赐魂环吸收"),true);
            return;
        }
        sendTrigger(40 + slot);
    }

    // ====================================================================== 副本维度判定 / 退出按钮

    /** 当前所在维度是否为需要显示「离开副本」按钮的副本维度。 */
    public static boolean isInDungeonDimension(MinecraftClient client) {
        if (client == null || client.world == null) {
            return false;
        }
        String id = client.world.getRegistryKey().getValue().toString();
        return "douluo:boss_arena".equals(id) || "douluo:seagod_realm".equals(id)
                || "douluo:tangmen_realm".equals(id) || "douluo:slaughter_city".equals(id);
    }

    public static String dungeonDisplayName(MinecraftClient client) {
        if (client == null || client.world == null) {
            return "副本";
        }
        String id = client.world.getRegistryKey().getValue().toString();
        switch (id) {
            case "douluo:boss_arena":
                return "Boss 战场";
            case "douluo:seagod_realm":
                return "海神领域";
            case "douluo:tangmen_realm":
                return "唐门秘境";
            case "douluo:slaughter_city":
                return "杀戮之都";
            default:
                return "副本";
        }
    }

    public static String dungeonExitHint(MinecraftClient client) {
        if (client == null || client.world == null) {
            return "";
        }
        String id = client.world.getRegistryKey().getValue().toString();
        switch (id) {
            case "douluo:boss_arena":
                return "Boss 战场中途退出将视为放弃本次挑战（不发放奖励）。";
            case "douluo:seagod_realm":
                return "海神九考进度会保留，可随时回海神岛再次进入。";
            case "douluo:tangmen_realm":
                return "将返回天斗城工坊街，唐门秘境进度保留。";
            case "douluo:slaughter_city":
                return "将返回入口小镇，百胜进度与奖励保留。";
            default:
                return "";
        }
    }

    // ====================================================================== HUD / overlays

    private static void renderOverlays(DrawContext context, float tickDelta) {
        if (BossStage.showingIntro()) return;
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.player == null || client.world == null) {
            return;
        }
        if (client.options == null || client.options.hudHidden) {
            return;
        }
        if (client.currentScreen != null) {
            return;
        }
        int sw = context.getScaledWindowWidth();
        int sh = context.getScaledWindowHeight();
        drawStatusHud(context, client, sw, sh);
        drawAbsorbHud(context, client, sw, sh);
        if (isInDungeonDimension(client)) {
            drawDungeonExitButton(context, client, sw, sh);
        }
        // v37：左上角小地图下方的任务指引（目标 / 地点 / 坐标距离方向）
        // 长按 R 魂技侧栏 / 长按 B 魂骨技侧栏位于同一区域时临时让位，避免任务指引遮挡列表
        if (!wheelOpen && !soulboneOpen && !(SceneOptions.current.hud && CombatInput.fighting())) {
            QuestGuideHud.render(context, client, sw, sh);
        }
        if (wheelOpen) {
            drawSkillSidebar(context, client, sw, sh);
        }
        if (soulboneOpen) {
            drawSoulBoneSidebar(context, client, sw, sh);
        }
    }

    /** v1.3.3 第三批：副本维度屏幕右侧常驻「离开副本」按钮（按 L 或 ESC 菜单中点击打开确认界面）。 */
    private static void drawDungeonExitButton(DrawContext context, MinecraftClient client, int sw, int sh) {
        int bw = 76;
        int bh = 27;
        int bx = sw - bw - 6;
        int by = Math.max(34, Math.min(sh - 90, sh / 2 - bh / 2));
        context.fill(bx, by, bx + bw, by + bh, 0xCC0B1220);
        context.drawBorder(bx, by, bw, bh, 0xFFFFD86B);
        context.fill(bx + 1, by + 1, bx + 3, by + bh - 1, 0xFFFFD86B);
        int tw = client.textRenderer.getWidth("离开副本");
        context.drawTextWithShadow(client.textRenderer, "离开副本", bx + (bw - tw) / 2 + 1, by + 5, 0xFFFFE6A3);
        drawScaledText(context, client, "[L] 确认", bx + bw / 2 - 15, by + 15, 0.68f, 0xFFBFE2FF);
    }

    private static void drawStatusHud(DrawContext context, MinecraftClient client, int sw, int sh) {
        long nowMs = System.currentTimeMillis();
        if (statusCacheAt == 0L || nowMs - statusCacheAt >= 120L) {
            stPower = ScoreUtil.get(client, "dl_power");
            stRealm = ScoreUtil.get(client, "dl_realm");
            stWuhun = ScoreUtil.get(client, "dl_wuhun");
            stAwakened = ScoreUtil.get(client, "dl_awakened");
            stRings = ScoreUtil.get(client, "dl_rings");
            stMana = ScoreUtil.get(client, "dl_mana");
            stManaMax = ScoreUtil.get(client, "dl_mana_max");
            stXtg = ScoreUtil.get(client, "dl_xtg");
            stExp = ScoreUtil.get(client, "dl_exp");
            stExpNeed = ScoreUtil.get(client, "dl_exp_need");
            stCap = ScoreUtil.get(client, "dl_cap");
            stGold = ScoreUtil.get(client, "dl_gold");
            stTool = ScoreUtil.get(client, "dl_tool");
            statusCacheAt = nowMs;
        }
        int power = stPower, realm = stRealm, wuhun = stWuhun, awakened = stAwakened, rings = stRings;
        int mana = stMana, manaMax = stManaMax, xtg = stXtg, exp = stExp, expNeed = stExpNeed, cap = stCap;
        if (cap <= 0) cap = 10;

        if(VitalHud.enabled()) {
            VitalHud.mana(context,sw,sh,mana,manaMax);
        } else {
            // ---- Mana (魂力) bar above the hearts ----
            int barW = 100;
            int barH = 5;
            int barX = sw / 2 - barW / 2;
            int barY = sh - 53;
            int denom = Math.max(1, manaMax);
            float ratio = Math.max(0.0f, Math.min(1.0f, mana / (float) denom));
            context.fill(barX - 1, barY - 1, barX + barW + 1, barY + barH + 1, 0xCC0B1220);
            context.drawBorder(barX - 1, barY - 1, barW + 2, barH + 2, 0xFF9CC4EE);
            int fillW = (int) Math.floor(barW * ratio);
            int fillColor = ratio > 0.3f ? 0xFF39A7FF : 0xFFFF8A3D;
            if (fillW > 0) {
                context.fill(barX, barY, barX + fillW, barY + barH, fillColor);
            }
            String manaText = "魂力 " + mana + " / " + Math.max(0, manaMax);
            context.drawCenteredTextWithShadow(client.textRenderer, manaText, sw / 2, barY - 11, 0xFFD6ECFF);
        }

        // ---- Bottom-left: compact soul master level / realm and martial soul name ----
        String realmName = (realm >= 0 && realm < REALM_NAMES.length) ? REALM_NAMES[realm] : "魂士";
        String wuhunName = (awakened == 1 && wuhun >= 1 && wuhun < WUHUN_NAMES.length)
                ? WUHUN_NAMES[wuhun] : "未觉醒";
        String line1;
        String line2;
        if (awakened == 1) {
            line1 = "Lv." + power + "/" + cap + " " + realmName + " · " + Math.min(9, Math.max(0, rings)) + "环";
            line2 = "武魂 " + wuhunName + " · 修为 " + exp + "/" + Math.max(1, expNeed) + (xtg == 1 ? " · 玄天功" : "");
        } else {
            line1 = "尚未觉醒武魂";
            line2 = "右键觉醒石";
        }
        int w1 = client.textRenderer.getWidth(line1);
        int w2 = client.textRenderer.getWidth(line2);
        int logicalW = Math.max(w1, w2) + 10;
        int logicalH = 25;
        float scale = 0.7f;
        int boxScreenW = Math.round(logicalW * scale);
        int boxScreenH = Math.round(logicalH * scale);
        int drawX = 4;
        int drawY = sh - boxScreenH - 3;
        // 若左下角空间不足，抬高到快捷栏上方，避免遮挡物品栏
        int hotbarLeft = sw / 2 - 91;
        if (drawX + boxScreenW > hotbarLeft) {
            drawY = Math.max(4, sh - 58);
        }
        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(drawX, drawY, 0.0f);
        matrices.scale(scale, scale, 1.0f);
        context.fill(0, 0, logicalW, logicalH, 0x990B1220);
        context.drawBorder(0, 0, logicalW, logicalH, 0x805EA8E0);
        context.drawTextWithShadow(client.textRenderer, line1, 4, 2, 0xFFFFD86B);
        context.drawTextWithShadow(client.textRenderer, line2, 4, 13, 0xFFEAF6FF);
        matrices.pop();

        // ---- Top-right: 金币栏（金魂币不占背包格子） + 已安装魂导器 ----
        String goldText = "金魂币 " + stGold;
        int gw = client.textRenderer.getWidth(goldText);
        int gx = sw - gw - 16;
        // Leave room for buffs and debuffs in their own vanilla rows. Boss cues own this corner in a fight.
        if (BossStage.engaged() || wheelOpen || soulboneOpen) return;
        int gy = 6;
        for (var status : client.player.getStatusEffects()) {
            if (status.shouldShowIcon()) gy = Math.max(gy, status.getEffectType().isBeneficial() ? 32 : 58);
        }
        if (client.isDemo()) gy += 15;
        context.fill(gx - 8, gy - 3, gx + gw + 8, gy + 11, 0x990B1220);
        context.drawBorder(gx - 8, gy - 3, gw + 16, 14, 0xFFD9B45A);
        context.drawTextWithShadow(client.textRenderer, goldText, gx, gy, 0xFFFFD86B);
        if (stTool >= 1 && stTool <= com.douluo.ui.SoulToolData.TIERS) {
            String toolText = "魂导器 " + com.douluo.ui.SoulToolData.nameOfTier(stTool)
                    + " +" + com.douluo.ui.SoulToolData.capacityOfTier(stTool) + "格";
            int tw = client.textRenderer.getWidth(toolText);
            int tx = sw - tw - 12;
            context.fill(tx - 6, gy + 14, tx + tw + 6, gy + 26, 0x880B1220);
            context.drawTextWithShadow(client.textRenderer, toolText, tx, gy + 16, 0xFF9FD4E8);
        }
    }

    private static void drawAbsorbHud(DrawContext context, MinecraftClient client, int sw, int sh) {
        if (absorbRemainTicks > 0) {
            int remain = Math.max(0, absorbRemainTicks);
            int total = Math.max(1, absorbTotalTicks);
            float prog = Math.max(0.0f, Math.min(1.0f, 1.0f - remain / (float) total));
            String name = absorbGod ? "神赐魂环" : absorbYear>0 ?
                    com.douluo.ui.RingMeta.fmtYear(absorbYear)+" 年" : "魂环";
            String nameLabel="入定  ·  "+name;
            int w=Math.min(sw-20,169),x=(sw-w)/2,y=Math.max(29,sh/8);
            int color=absorbGod?0xFFFFD17B:0xFF8DDED9;
            String remaining=String.format(Locale.ROOT,"%.1f s",remain/20.0f);
            context.fill(x,y,x+w,y+28,0xD1081420);
            context.fill(x,y,x+2,y+28,color);
            context.drawTextWithShadow(client.textRenderer,nameLabel,x+7,y+4,color);
            context.drawTextWithShadow(client.textRenderer,remaining,x+w-6-client.textRenderer.getWidth(remaining),y+4,0xFFFBE3AB);
            context.fill(x+7,y+15,x+w-6,y+17,0xFF36495A);
            context.fill(x+7,y+15,x+7+(int)((w-13)*prog),y+17,color);
            drawScaledText(context,client,absorbGod?"受击中断，稍后重试":"受击中断，魂环保留",x+7,y+20,.72f,0xFFC1D0DC);
            return;
        }
        LooseRings.hint(context,client,sw,sh,KEY_PICKUP);
    }

    private static void drawScaledText(DrawContext context, MinecraftClient client, String text, int x, int y,
                                       float scale, int color) {
        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(x, y, 0.0f);
        matrices.scale(scale, scale, 1.0f);
        context.drawTextWithShadow(client.textRenderer, text, 0, 0, color);
        matrices.pop();
    }

    /**
     * v29 魂技左侧边栏：紧凑竖排 10 张卡片（1~9 需对应魂环，第 10 槽为神赐环归位后解锁的神技），
     * 滚轮上下滚动切换高亮栏位，数字键 1~9/0 也可直选。
     */
    private static void drawSkillSidebar(DrawContext context, MinecraftClient client, int sw, int sh) {
        int rings = ScoreUtil.get(client, "dl_rings");
        int wuhun = ScoreUtil.get(client, "dl_wuhun");
        int x = 4;
        int width = Math.max(96, Math.min(122, sw / 5));
        int headerH = 13;
        int footerH = 11;
        int gap = 2;
        int avail = sh - 30;
        int rowH = Math.max(16, Math.min(25, (avail - headerH - footerH - (WHEEL_SLOT_COUNT - 1) * gap) / WHEEL_SLOT_COUNT));
        int totalH = headerH + WHEEL_SLOT_COUNT * rowH + (WHEEL_SLOT_COUNT - 1) * gap + footerH;
        int startY = Math.max(4, (sh - 24 - totalH) / 2);

        // 半透明底板，让侧栏在复杂场景里也清晰可读
        context.fill(x - 2, startY - 2, x + width + 2, startY + totalH + 2, 0x66060B12);

        // 顶栏
        context.fill(x, startY, x + width, startY + headerH, 0xCC0E1826);
        context.drawBorder(x, startY, width, headerH, 0xFFD9B45A);
        drawScaledText(context, client, "魂技侧栏 · 滚轮选择", x + 4, startY + 3, 0.68f, 0xFFFFE6A3);

        for (int slot = 1; slot <= WHEEL_SLOT_COUNT; slot++) {
            int y = startY + headerH + (slot - 1) * (rowH + gap);
            drawSidebarOption(context, client, slot, x, y, width, rowH, wuhun, rings, wheelSelection == slot);
        }

        // 底栏操作提示
        int fy = startY + headerH + WHEEL_SLOT_COUNT * rowH + (WHEEL_SLOT_COUNT - 1) * gap;
        context.fill(x, fy, x + width, fy + footerH, 0xCC0E1826);
        context.drawBorder(x, fy, width, footerH, 0xFF3B556E);
        drawScaledText(context, client, "松开 R 释放 · 1~9/0 直选", x + 4, fy + 2, 0.64f, 0xFFBFE2FF);
    }

    private static void drawSidebarOption(DrawContext context, MinecraftClient client, int slot, int x, int y,
                                          int w, int h, int wuhun, int rings, boolean selected) {
        boolean activeSlot = slot >= 1 && slot <= ACTIVE_SKILL_SLOTS;
        boolean unlocked = activeSlot && skillUnlocked(client,slot,rings);
        int accent = activeSlot ? SIDEBAR_ACCENTS[slot - 1] : 0xFF4B5563;
        int bg;
        int border;
        int titleColor;
        int infoColor;
        if (selected) {
            bg = 0xF01C3D66;
            border = 0xFFFFD86B;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFD6ECFF;
        } else if (unlocked) {
            bg = 0xCC0E1826;
            border = accent;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFBFE2FF;
        } else if (activeSlot) {
            bg = 0x99202630;
            border = 0x885B6472;
            titleColor = 0xFF9CA3AF;
            infoColor = 0xFF7C8594;
        } else {
            bg = 0x88101A24;
            border = 0x663B4655;
            titleColor = 0xFF7A8494;
            infoColor = 0xFF5B6678;
        }
        context.fill(x, y, x + w, y + h, bg);
        if (selected) {
            context.fill(x, y, x + 3, y + h, 0xFFFFD86B);
        }
        context.drawBorder(x, y, w, h, border);

        // 左侧图标位（方可梦式小方块）：显示栏位序号，颜色对应魂环品质
        int badge = Math.min(16, h - 3);
        int bx = x + 5;
        int by = y + (h - badge) / 2;
        int badgeColor = unlocked ? accent : (activeSlot ? 0xFF556070 : 0xFF3A4350);
        context.fill(bx, by, bx + badge, by + badge, badgeColor);
        if (selected) {
            context.drawBorder(bx, by, badge, badge, 0xFFFFFFFF);
        }
        String num = String.valueOf(slot);
        int numW = client.textRenderer.getWidth(num);
        context.drawTextWithShadow(client.textRenderer, num,
                bx + (badge - numW) / 2, by + Math.max(0, (badge - 8) / 2),
                selected ? 0xFF08111C : 0xFFF8FAFC);

        String name;
        if (wuhun >= 1 && wuhun <= SKILL_NAMES.length && slot >= 1 && slot <= SKILL_NAMES[wuhun - 1].length) {
            // SKILL_NAMES 以武魂 id 1 为第 0 行；wuhun 是 1-based，必须减 1 取行，否则会错位成下一个武魂的魂技
            name = SKILL_NAMES[wuhun - 1][slot - 1];
        } else {
            name = "？？？";
        }

        int textX = bx + badge + 5;
        int cdTicks = unlocked ? Math.max(0, ScoreUtil.get(client, "dl_cd_skill" + slot)) : 0;
        int baseTicks = SkillEffectInfo.cooldown(wuhun,slot);
        if (h < 21) {
            // 屏幕较矮时压成单行紧凑卡片：左侧技能名 + 右侧剩余冷却秒数（技能名过长时自动缩放，避免压到右侧秒数或溢出卡片）
            boolean showRem = unlocked && cdTicks > 0;
            int nameAvail = w - (textX - x) - 5 - (showRem ? 36 : 0);
            float nameScale = Math.min(1.0f, nameAvail / (float) Math.max(1, client.textRenderer.getWidth(name)));
            if (nameScale < 0.92f) {
                drawScaledText(context, client, name, textX, y + (h - 8) / 2 + 1, Math.max(0.5f, nameScale), titleColor);
            } else {
                context.drawTextWithShadow(client.textRenderer, name, textX, y + (h - 8) / 2, titleColor);
            }
            if (showRem) {
                String rem = String.format(Locale.ROOT, "%.1fs", cdTicks / 20.0);
                float remScale = 0.58f;
                int remW = (int) Math.ceil(client.textRenderer.getWidth(rem) * remScale);
                drawScaledText(context, client, rem, Math.max(textX, x + w - 5 - remW),
                        y + (h - 8) / 2 + 1, remScale, 0xFFFFC56B);
            }
        } else {
            context.drawTextWithShadow(client.textRenderer, name, textX, y + 2, titleColor);
            String info;
            if (!unlocked) {
                info = slot == 10 ? "未解锁 · 需神赐环归位" : "未解锁 · 需第" + requiredRings(slot) + "魂环";
            } else {
                info = "耗" + SkillEffectInfo.cost(wuhun,slot) + " 冷" + String.format(Locale.ROOT, "%.0f", baseTicks / 20.0) + "s"
                        + (cdTicks > 0 ? " 剩" + String.format(Locale.ROOT, "%.1f", cdTicks / 20.0) + "s" : " 就绪");
            }
            // 按可用宽度自适应缩放，保证文字不超出侧边栏卡片范围
            int availW = Math.max(20, x + w - 5 - textX);
            float infoScale = Math.min(0.64f,
                    availW / (float) Math.max(1, client.textRenderer.getWidth(info)));
            drawScaledText(context, client, info, textX, y + 11, infoScale, infoColor);
        }

        // v1.3.3 第三批：冷却进度条（严格限制在卡片左右内边距以内，不超出侧边栏）
        if (unlocked) {
            int barX = x + 4;
            int barW = w - 8;
            int barY = y + h - (h >= 21 ? 4 : 3);
            int barH = 2;
            context.fill(barX, barY, barX + barW, barY + barH, 0xFF223041);
            int fillW;
            int fillColor;
            if (cdTicks > 0) {
                float frac = baseTicks > 0 ? Math.min(1.0f, cdTicks / (float) baseTicks) : 1.0f;
                fillW = Math.max(1, Math.round(barW * frac));
                fillColor = 0xFFFFB454;
            } else {
                fillW = barW;
                fillColor = 0xFF4ADE80;
            }
            context.fill(barX, barY, barX + fillW, barY + barH, fillColor);
        }
    }

    /**
     * v1.3.1 魂骨技左侧栏：长按 B 呼出，紧凑竖排 6 个部位（头/躯干/左臂/右臂/左腿/右腿），
     * 显示已吸收魂骨的年份品质与魂骨技名，滚轮上下循环选择，松开 B 释放选中部位。
     */
    private static void drawSoulBoneSidebar(DrawContext context, MinecraftClient client, int sw, int sh) {
        int x = 4;
        int width = Math.max(150, Math.min(190, sw / 4));
        int headerH = 13;
        int footerH = 11;
        int gap = 2;
        int avail = sh - 30;
        int rowH = Math.max(22, Math.min(34, (avail - headerH - footerH - (SOULBONE_SLOT_COUNT - 1) * gap) / SOULBONE_SLOT_COUNT));
        int totalH = headerH + SOULBONE_SLOT_COUNT * rowH + (SOULBONE_SLOT_COUNT - 1) * gap + footerH;
        int startY = Math.max(4, (sh - 24 - totalH) / 2);

        context.fill(x - 2, startY - 2, x + width + 2, startY + totalH + 2, 0x66060B12);

        context.fill(x, startY, x + width, startY + headerH, 0xCC0E1826);
        context.drawBorder(x, startY, width, headerH, 0xFFD9B45A);
        drawScaledText(context, client, "魂骨技侧栏 · 滚轮选择", x + 4, startY + 3, 0.68f, 0xFFFFE6A3);

        for (int part = 0; part < SOULBONE_SLOT_COUNT; part++) {
            int y = startY + headerH + part * (rowH + gap);
            int q = ScoreUtil.get(client, "dl_sb_q" + part);
            drawSoulBoneOption(context, client, part, q, x, y, width, rowH, soulboneSelection == part);
        }

        int fy = startY + headerH + SOULBONE_SLOT_COUNT * rowH + (SOULBONE_SLOT_COUNT - 1) * gap;
        context.fill(x, fy, x + width, fy + footerH, 0xCC0E1826);
        context.drawBorder(x, fy, width, footerH, 0xFF3B556E);
        drawScaledText(context, client, "松开 B 释放 · 滚轮选择", x + 4, fy + 2, 0.64f, 0xFFBFE2FF);
    }

    private static void drawSoulBoneOption(DrawContext context, MinecraftClient client, int part, int quality,
                                           int x, int y, int w, int h, boolean selected) {
        boolean owned = quality >= 1 && quality <= SoulBoneData.QUALITY_TIERS;
        int accent = owned ? SoulBoneData.QUALITY_COLORS[quality - 1] : 0xFF4B5563;
        int bg;
        int border;
        int titleColor;
        int infoColor;
        if (selected) {
            bg = 0xF01C3D66;
            border = 0xFFFFD86B;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFD6ECFF;
        } else if (owned) {
            bg = 0xCC0E1826;
            border = accent;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFBFE2FF;
        } else {
            bg = 0x99202630;
            border = 0x885B6472;
            titleColor = 0xFF9CA3AF;
            infoColor = 0xFF7C8594;
        }
        context.fill(x, y, x + w, y + h, bg);
        if (selected) {
            context.fill(x, y, x + 3, y + h, 0xFFFFD86B);
        }
        context.drawBorder(x, y, w, h, border);

        int badge = Math.min(18, h - 4);
        int bx = x + 6;
        int by = y + (h - badge) / 2;
        context.fill(bx, by, bx + badge, by + badge, owned ? accent : 0xFF3A4350);
        if (selected) {
            context.drawBorder(bx, by, badge, badge, 0xFFFFFFFF);
        }
        String num = String.valueOf(part + 1);
        int numW = client.textRenderer.getWidth(num);
        context.drawTextWithShadow(client.textRenderer, num,
                bx + (badge - numW) / 2, by + Math.max(0, (badge - 8) / 2),
                owned ? 0xFF08111C : 0xFFC7D2DE);

        int left = owned ? Math.max(0, ScoreUtil.get(client, "dl_bc" + part)) : 0;
        String remaining = ((left + 1) / 2 / 10) + "." + ((left + 1) / 2 % 10) + "s";
        String title;
        String info;
        if (owned) {
            title = SoulBoneData.PART_NAMES[part] + " · " + SoulBoneData.skillName(part);
            info = SoulBoneData.QUALITY_NAMES[quality - 1] + "魂骨 · " + (left > 0 ? "冷却 " + remaining : "已就绪");
            if (left > 0) {
                infoColor = 0xFFFFCF92;
                if (h < 26) title = SoulBoneData.PART_NAMES[part] + " · " + remaining;
                int ready = w - 6 - Math.min(w - 6, left * (w - 6) / SoulBoneData.COOLDOWN_TICKS);
                context.fill(x + 3, y + h - 3, x + w - 3, y + h - 2, 0xFF20364C);
                if (ready > 0) context.fill(x + 3, y + h - 3, x + 3 + ready, y + h - 2, 0xFFFFBC76);
            }
        } else {
            title = SoulBoneData.PART_NAMES[part] + " · 未吸收";
            info = "该部位尚无魂骨";
        }
        int textX = bx + badge + 5;
        if (h < 26) {
            context.drawTextWithShadow(client.textRenderer, title, textX, y + (h - 8) / 2, titleColor);
        } else {
            context.drawTextWithShadow(client.textRenderer, title, textX, y + 4, titleColor);
            drawScaledText(context, client, info, textX, y + 16, 0.64f, infoColor);
        }
    }
}