package com.douluo.ui.client;

import net.minecraft.util.Identifier;

import java.util.HashMap;
import java.util.Map;

/**
 * v49：视觉小说对话立绘库。
 * 标题（===== 标题 =====）或说话人命中关键词时，返回模组内置立绘贴图：
 *   assets/douluoui/textures/gui/portrait/<id>.png（440×368，由参考图库 + 网上检索的斗罗大陆动画截图裁切）。
 * 未命中时返回 null，DialogScreen 回退到原来的「角色名首字」菱形徽记。
 */
public final class PortraitLibrary {
    private PortraitLibrary() {}

    /** 关键词 → 立绘 id（按顺序匹配标题或说话人，先到先得）。 */
    private static final String[][] RULES = {
            {"老杰克", "laojieke"},
            {"玉小刚", "yuxiaogang"},
            {"楼高", "louchao"},
            {"钱通", "qiantong"},
            {"墨衡", "moheng"},
            {"阿七", "aqi"},
            {"唐三", "tangsan"},
            {"小舞", "xiaowu"},
            {"戴沐白", "daimubai"},
            {"马红俊", "mahongjun"},
            {"奥斯卡", "aosika"},
            {"宁荣荣", "ningrongrong"},
            {"朱竹清", "zhuzhuqing"},
            {"老周", "laozhou"},
            {"尘心", "chenxin"},
            {"独孤博", "dugu_bo"},
            {"唐昊", "tanghao"},
            {"古榕", "gurong"},
            {"唐晨", "tangchen"},
            {"波塞西", "boshaixi"},
            {"胡列娜", "huliena"},
            {"邪月", "xieyue"},
            {"焱", "yan"},
            {"比比东", "bibidong"},
            {"千仞雪", "qianrenxue"},
            {"泰坦巨猿", "erming"},
            {"二明", "erming"},
            {"天青牛蟒", "daming"},
            {"大明", "daming"},
            {"冰碧帝皇蝎", "bingdi"},
            {"冰帝", "bingdi"},
            {"深海魔鲸王", "whale"},
            {"无尽深海之主", "whale"},
            {"秦岳", "qinyue"},
            {"白霜", "baishuang"},
            {"沈墨", "shenmo"},
            {"海月", "haiyue"},
            {"阿萝", "aluo"},
            {"石伯", "shibo"},
            {"青禾", "qinghe"},
            {"影七", "yingqi"},
            {"霍安", "huoan"},
            {"血玛丽", "xuemali"},
            {"血腥玛丽", "xuemali"},
            {"柳三变", "liusanbian"},
            {"血衣", "xueyi"},
            {"司仪", "siyi"},
            {"黑市老板", "heishi"},
            {"陈伯", "chenbo"},
            {"墨问", "mowen"},
    };

    /** 非角色的调查/密函类剧情共用「圣魂村夜色」线索图。 */
    private static final String[] CLUE_WORDS = {
            "调查痕迹", "染血密函", "血信", "密函", "失窃证据", "证据", "血迹", "线索", "腥红", "腥红之核",
            "第一章", "第二章", "第三章", "第四章", "终章", "结局", "道路", "主线",
            "吸收魂核", "摧毁魂核", "封印魂核", "史莱克的回信", "寄往武魂城", "求证天斗皇室",
            "七宝琉璃宗自查", "贴身收好", "复命", "湖畔蚀魂营地"
    };

    private static final Map<String, Identifier> CACHE = new HashMap<>();

    private static Identifier tex(String id) {
        return CACHE.computeIfAbsent(id, k -> new Identifier("douluoui", "textures/gui/portrait/" + k + ".png"));
    }

    public static Identifier resolve(String title, String speaker) {
        String t = title == null ? "" : title;
        String s = speaker == null ? "" : speaker;
        for (String[] r : RULES) {
            if (t.contains(r[0]) || s.contains(r[0])) {
                return tex(r[1]);
            }
        }
        for (String w : CLUE_WORDS) {
            if (t.contains(w) || s.contains(w)) {
                return tex("clue");
            }
        }
        return null;
    }

    /** 供探针/调试使用：返回全部需要打包进 jar 的立绘 id。 */
    public static String[] allIds() {
        java.util.LinkedHashSet<String> ids = new java.util.LinkedHashSet<>();
        for (String[] r : RULES) ids.add(r[1]);
        ids.add("clue");
        return ids.toArray(new String[0]);
    }
}