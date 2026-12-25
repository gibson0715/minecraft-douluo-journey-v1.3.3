package com.douluo.ui;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * V1.3.5 对话叙事层：13 位 Boss 战场的战后后日谈 / 失败再战文案。
 * 由 DialogBridge 在收到数据包胜标记（[[DL_POST_WIN:<key>]]）或玩家在 boss_arena 阵亡后下发。
 */
public final class BossEpilogues {
    public static final class BossInfo {
        public final int id;
        public final String key;
        public final String name;
        public final String title;
        public final String winLine1;
        public final String winLine2;

        BossInfo(int id, String key, String name, String title, String winLine1, String winLine2) {
            this.id = id;
            this.key = key;
            this.name = name;
            this.title = title;
            this.winLine1 = winLine1;
            this.winLine2 = winLine2;
        }

        public String retryCommand() {
            return "function douluo:gameplay/boss/arena_try_" + key;
        }
    }

    private static final Map<String, BossInfo> BY_KEY = new LinkedHashMap<>();
    private static final Map<Integer, BossInfo> BY_ID = new LinkedHashMap<>();

    private static void add(int id, String key, String name, String title, String win1, String win2) {
        BossInfo info = new BossInfo(id, key, name, title, win1, win2);
        BY_KEY.put(key, info);
        BY_ID.put(id, info);
    }

    static {
        add(1, "titan_ape", "泰坦巨猿", "泰坦巨猿 · 星斗大森林之王·二明",
                "二明重重落地，林海随之震颤。它朝天发出一声长啸，像是终于认可了你的胆魄。",
                "星斗大森林的风吹散了尘土，一缕醇厚的魂力正缓缓沉入你的四肢百骸。");
        add(2, "azure_bull_python", "天青牛蟒", "天青牛蟒 · 星斗大森林帝皇·大明",
                "牛首缓缓垂落，碧色水雾中的巨影收敛了威压，星斗大森林最古老的守望者记住了你的名字。",
                "大明的目光扫过你的魂环，像是在衡量一颗新星，是否值得托付更深的秘密。");
        add(3, "ice_scorpion", "冰碧帝皇蝎", "冰碧帝皇蝎 · 极北冰原的冰帝",
                "极北的寒风仿佛静止了一瞬。冰帝收起了足以冻结灵魂的寒光，冰晶在它身后碎成万千星屑。",
                "彻骨的寒意仍残留在指尖，但你知道——正是这份寒冷，淬炼出了更坚韧的魂力。");
        add(4, "deep_sea_whale", "深海魔鲸王", "深海魔鲸王 · 无尽深海之主",
                "海面翻涌的巨浪终于平息，深海魔鲸王庞大的身影缓缓沉入幽暗海沟，只留下一道久久不散的白浪。",
                "咸涩的海风扑面而来，你听见深海尽头的涛声里，似乎藏着通往神位的古老回响。");
        add(5, "hu_lie_na", "胡列娜", "胡列娜 · 武魂殿黄金一代·妖狐",
                "妖狐的魅影在尘光中散开。胡列娜退后半步，唇角仍带着一丝不服输的笑意：“这次，算你赢了。”",
                "她甩了甩长发，转身时声音轻得像风：“下次可不会这么简单——我记住你了。”");
        add(6, "xie_yue", "邪月", "邪月 · 武魂殿黄金一代",
                "月刃落地发出清脆的回响。邪月抬手擦去嘴角的血迹，神情冷峻，却还是朝你点了点头。",
                "武魂殿黄金一代的锋芒并未折断，而你已证明，自己足以与这份锋芒正面相抗。");
        add(7, "yan", "焱", "焱 · 武魂殿黄金一代·火焰领主",
                "烈焰在战场上渐渐熄灭，最后一缕火星落在焦土上。焱抿了抿嘴，哼声道：“别得意，下次我可不会留手。”",
                "余温尚存，你的魂力却比战前更加凝实，仿佛也在这团烈火里被锻打了一遍。");
        add(8, "gu_rong", "古榕", "古榕 · 骨斗罗·七宝琉璃宗守护者",
                "骨龙的长吟缓缓消散。古榕拂去肩上的尘灰，苍老的眼中浮起几分赞许：“后生可畏。”",
                "作为七宝琉璃宗的守护者，他很少认可外人；今日却亲手为你让开了前路。");
        add(9, "tang_hao", "唐昊", "唐昊 · 昊天斗罗",
                "昊天锤的沉重余音在空气中久久回荡。唐昊沉默片刻，将目光从你身上移开，淡淡丢下一句：“还能再站直点。”",
                "那既是敲打，也是承认。你握紧了手，知道这条通往更强者的路，已经真正开始。");
        add(10, "bo_sai_xi", "波塞西", "波塞西 · 海神岛大祭司",
                "海神岛的潮声渐柔，波塞西收回权杖，目光如海面月光般平静：“你比我想象的更接近那个答案。”",
                "大祭司的认可来之不易，而九考的尽头，仍在更高处等待。");
        add(11, "tang_chen", "唐晨", "唐晨 · 杀戮之王·修罗斗罗",
                "杀戮之都的暗红天幕下，唐晨缓缓收刀。他望着你，眼底的疯狂褪去，只余一位老者的清明：“修罗之路，果然没有尽头。”",
                "那柄曾令整片大陆颤抖的剑意，此刻像一道烙印，留在了你的武魂深处。");
        add(12, "tang_san", "唐三", "唐三 · 史莱克学院·蓝银皇",
                "蓝银皇自地面悄然收拢，唐三稳稳落地，脸上露出由衷的笑意：“看来，我又多了一个必须全力以赴的对手。”",
                "这一战没有真正的失败者。你从他眼中看见了自己继续向前的理由。");
        add(13, "bi_dong", "比比东", "比比东 · 武魂殿教皇·死亡蛛皇",
                "死亡蛛皇的威压如潮水般退去。比比东立在废墟之上，尽管脸色苍白，神情却依旧高傲：“你……终于走到了这里。”",
                "武魂殿的阴影不会因一场胜负而散去，但此刻，你已拥有直面它的力量。");
    }

    private BossEpilogues() {
    }

    public static BossInfo byKey(String key) {
        return key == null ? null : BY_KEY.get(key);
    }

    public static BossInfo byId(int id) {
        return BY_ID.get(id);
    }

    public static String[] victoryBody(BossInfo info) {
        return new String[]{
                info.winLine1,
                info.winLine2,
                "战后余波：『" + info.name + "』的战场已归于平静，所有伤痕都会化作前行的勋章。"
        };
    }

    public static String[] defeatBody(BossInfo info) {
        return new String[]{
                "你的意识从『" + info.name + "』的战场中被震退……",
                "魂力尚未散尽。调整呼吸、重整魂环，战场的大门仍会为你再次开启。"
        };
    }

    public static String victoryOptionLabel() {
        return "收下战利品，继续前行";
    }

    public static String retryOptionLabel() {
        return "★ 再战一次 · 夺回场子";
    }

    public static String restOptionLabel() {
        return "暂作休整，稍后再来";
    }
}