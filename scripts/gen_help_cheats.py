# -*- coding: utf-8 -*-
"""生成「斗罗大陆 · 作弊指令大全」游戏内 UI 手册（多页 tellraw + clickEvent）。
输出：
  gameplay/help_cheats.mcfunction            目录页
  gameplay/help_cheats/<page>.mcfunction     9 个分类页
并同时输出 markdown 版 work_gameplay/docs/help_cheats.md 供外部说明文档使用。
"""
import json
import os
import re

DP = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay"
FN = os.path.join(DP, "data", "douluo", "functions")
GAME = os.path.join(FN, "gameplay")
TP = r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world\datapacks\douluo_teleport\data\douluo\functions"
OUT_DIR = os.path.join(GAME, "help_cheats")
MD_OUT = r"D:\Users\32088\桌面\mc\work_gameplay\docs\help_cheats.md"


def J(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def tell(json_obj):
    return "tellraw @s " + J(json_obj)


def plain(text, color="white", bold=False):
    d = {"text": text, "italic": False, "color": color}
    if bold:
        d["bold"] = True
    return tell(d)


def button_row(cmd, text, hover=None):
    d = {"text": text, "italic": False, "color": "white",
         "clickEvent": {"action": "run_command", "value": cmd}}
    if hover:
        d["hoverEvent"] = {"action": "show_text", "contents": {"text": hover, "italic": False, "color": "yellow"}}
    return tell(d)


def buttons_row(items):
    arr = []
    for label, cmd, hover, color in items:
        d = {"text": label, "color": color, "bold": True,
             "clickEvent": {"action": "run_command", "value": cmd}}
        if hover:
            d["hoverEvent"] = {"action": "show_text", "contents": {"text": hover, "italic": False, "color": "yellow"}}
        arr.append(d)
    return tell(arr)


def nav():
    return buttons_row([
        ("[← 返回作弊指令目录]", "/function douluo:gameplay/help_cheats", "回到作弊指令分类目录", "aqua"),
        ("  [返回玩法说明]", "/function douluo:gameplay/help", "打开魂师玩法说明", "gold"),
    ])


# ---------- 数据 ----------
WUHUN = ["", "昊天锤", "蓝电霸王龙", "邪火凤凰", "白虎", "七杀剑", "六翼天使", "蓝银皇", "碧磷蛇皇",
         "幽冥灵猫", "奇茸通天菊", "死亡蛛皇", "鬼魅", "七宝琉璃塔", "九心海棠", "香肠", "柔骨兔"]

BOSSES = [
    # key, 名称, 称号/位置, 等级, 挑战令地点, 奖励描述
    ("titan_ape", "泰坦巨猿", "星斗大森林·中心湖", 80, "星斗大森林（含中心湖）", "45 金魂币、4 魂环结晶、2 魂骨碎片、1 枚十万年魂环"),
    ("azure_bull_python", "天青牛蟒", "星斗大森林·中心湖", 80, "星斗大森林（含中心湖）", "45 金魂币、4 魂环结晶、2 魂骨碎片、1 枚十万年魂环"),
    ("ice_scorpion", "冰碧帝皇蝎", "极北之地·冰原", 40, "极北之地", "70 金魂币、6 魂环结晶、3 魂骨碎片、1 枚十万年魂环"),
    ("deep_sea_whale", "深海魔鲸王", "瀚海城港口外近海", 50, "瀚海城港口近海", "90 金魂币、8 魂环结晶、4 魂骨碎片、1 枚十万年魂环"),
    ("hu_lie_na", "胡列娜", "武魂城大广场·教皇殿前", 20, "武魂城 / 教皇殿 / 武魂圣殿", "35 金魂币、3 魂环结晶、2 魂骨碎片"),
    ("xie_yue", "邪月", "武魂城", 20, "武魂城", "35 金魂币、3 魂环结晶、2 魂骨碎片"),
    ("yan", "焱", "武魂城", 25, "武魂城", "35 金魂币、3 魂环结晶、2 魂骨碎片"),
    ("gu_rong", "古榕", "七宝琉璃宗", 50, "七宝琉璃宗", "80 金魂币、6 魂环结晶、3 魂骨碎片"),
    ("tang_hao", "唐昊", "昊山村 / 昊天宗", 60, "昊山村 / 昊天宗", "120 金魂币、8 魂环结晶、4 魂骨碎片、1 枚十万年魂环"),
    ("bo_sai_xi", "波塞西", "海神岛·海神殿", 70, "海神岛 / 海神殿", "160 金魂币、10 魂环结晶、5 魂骨碎片、1 枚十万年魂环"),
    ("tang_chen", "唐晨", "杀戮之都·杀神祭坛", 80, "杀戮之都·杀神祭坛（另需百胜资格）", "300 金魂币、15 魂环结晶、8 魂骨碎片、1 枚十万年魂环"),
    ("tang_san", "唐三", "史莱克学院·操场", 30, "史莱克学院操场", "80 金魂币、6 魂环结晶、3 魂骨碎片、1 枚万年魂环，并永久习得玄天功"),
    ("bi_dong", "比比东", "武魂城·教皇殿", 75, "武魂城·教皇殿", "180 金魂币、12 魂环结晶、5 魂骨碎片、1 枚十万年魂环"),
]
BOSS_TRIG = {"titan_ape": 80, "azure_bull_python": 81, "ice_scorpion": 82, "deep_sea_whale": 83, "hu_lie_na": 84,
             "xie_yue": 85, "yan": 86, "gu_rong": 87, "tang_hao": 88, "bo_sai_xi": 89, "tang_chen": 90,
             "tang_san": 91, "bi_dong": 92}

TP_LIST = [
    # 分组, key, 名称, 坐标
    ("出生点 · 学院 · 城镇 · 魂兽区域", [
        ("spawn", "圣魂村出生点", "-1822, 66, 542"),
        ("shenghun", "圣魂村", "-1822, 66, 542"),
        ("nuoding", "诺丁城", "-2088, 68, 256"),
        ("hunt_soul", "猎魂森林", "-1252, 66, -232"),
        ("suotuo", "索托城", "-484, 70, 380"),
        ("shrek_old", "史莱克学院（索托城东侧）", "-490, 68, 660"),
        ("xilu", "西鲁城", "564, 69, -358"),
        ("xingdou_town", "星斗大森林外围小镇", "712, 67, -56"),
        ("xingdou_lake", "星斗大森林·中心湖（面朝泰坦巨猿/天青牛蟒）", "1966, 71, 422"),
        ("xierweisi", "西尔维斯城", "506, 70, -1024"),
        ("balake", "巴拉克城", "-958, 70, -768"),
        ("longxing", "龙兴城", "1754, 70, 1380"),
        ("luori", "落日森林·冰火两仪眼", "-520, 70, -1686"),
        ("hunt", "皇家狩猎场", "1120, 74, -1130"),
        ("jibei", "极北之地", "2200, 92, -3200"),
    ]),
    ("天斗城及周边", [
        ("tiandou", "天斗城", "1350, 72, -1684"),
        ("tiandou_palace", "天斗皇宫·太极殿前", "1332, 76, -1790"),
        ("yuexuan", "月轩", "1410, 72, -1691"),
        ("tiandou_arena", "天斗大斗魂场", "1237, 72, -1598"),
        ("tiandou_auction", "天斗拍卖场", "1310, 72, -1650"),
        ("tangmen", "唐门", "1448, 79, -1798"),
        ("wuhun_shengdian", "天斗城·武魂圣殿", "1209, 72, -1754"),
        ("lanshi", "蓝霸学院（史莱克新址）", "1448, 72, -1664"),
        ("tiandou_college", "天斗皇家学院", "1332, 96, -2164"),
        ("qibao", "七宝琉璃宗", "598, 84, -1702"),
        ("landian", "蓝电霸王龙家族", "398, 78, -1396"),
        ("xiangjia", "象甲宗", "882, 75, -2048"),
        ("jialing", "嘉陵关", "768, 86, -1352"),
        ("haoshan", "昊山村", "2930, 82, -1900"),
        ("haotian", "昊天宗", "3262, 152, -2011"),
    ]),
    ("星罗 · 武魂城 · 海神岛 · 杀戮之都", [
        ("xingluo", "星罗城", "2472, 72, 1912"),
        ("xingluo_palace", "星罗皇宫", "2458, 72, 1817"),
        ("gengxin", "庚辛城", "784, 70, 2048"),
        ("hanhai", "瀚海城", "-2668, 66, -358"),
        ("haiji", "瀚海城港口", "-2803, 63, -358"),
        ("zizhen", "紫珍珠岛", "-2958, 69, -744"),
        ("haishen_dian", "海神岛·海神殿", "-3850, 118, 229"),
        ("haima", "海神岛·海马圣柱（海中海）", "-3850, 75, 153"),
        ("wuhun_city", "武魂城·大广场", "3584, 72, 1041"),
        ("jiaohuang", "武魂城·教皇殿前", "3584, 101, 891"),
        ("shalu_town", "杀戮之都·入口小镇", "1150, 88, -2982"),
        ("shalu_city", "杀戮之都·入口广场（独立维度）", "0, 40, 338"),
    ]),
]

NPCS = [
    (51, "比比东"), (52, "唐三"), (53, "小舞"), (54, "戴沐白"), (55, "朱竹清"), (56, "宁荣荣"), (57, "奥斯卡"),
    (58, "马红俊"), (59, "玉小刚"), (60, "唐昊"), (61, "波塞西"), (62, "胡列娜"), (63, "邪月"), (64, "焱"),
    (65, "千仞雪"), (66, "独孤博"), (67, "尘心"), (68, "古榕"), (69, "唐晨"), (70, "泰坦巨猿"), (71, "天青牛蟒"),
    (72, "冰碧帝皇蝎"), (73, "深海魔鲸王"), (74, "血衣"), (75, "司仪"), (76, "黑市老板"),
]
GIFTS = [
    (100, "小舞", "疗伤药 ×2"), (101, "玉小刚", "魂力药剂 ×1"), (102, "奥斯卡", "疗伤药 ×2"),
    (103, "宁荣荣", "护盾 IV（120 秒）"), (104, "独孤博", "解毒剂 ×2"), (105, "千仞雪", "魂力药剂 ×1"),
    (106, "尘心", "力量 II（90 秒）"), (107, "戴沐白", "疗伤药 ×1"), (108, "朱竹清", "速度 II（90 秒）"),
    (109, "马红俊", "防火（120 秒）"),
]
BEASTS = [
    ("mandala_snake", "曼陀罗蛇"), ("man_face_spider", "人面魔蛛"), ("ghost_wolf", "幽冥狼"),
    ("phoenix_tail_snake", "凤尾鸡冠蛇"), ("earth_bear", "大地暴熊"), ("ice_snow_fox", "冰晶雪狐"),
    ("amethyst_wing_lion", "紫晶翼狮"), ("gale_wolf", "疾风魔狼"), ("icefield_scorpion", "冰原冰蝎"),
    ("purple_thunder_eagle", "紫雷鹰"), ("dark_gold_bear", "暗金恐爪熊"), ("crypt_spider_empress", "地穴蛛皇"),
    ("polar_snow_ape", "极北雪猿"), ("soul_eater_flower", "噬魂妖花"), ("golden_crocodile_king", "黄金鳄王"),
    ("xuanbing_snake_emperor", "玄冰蛇皇"),
]
COMMON_ITEMS = [
    ("common_coin_gold", "金魂币 ×1", "通用货币，可在商队/NPC 处购买挑战令、悬赏令、魂骨碎片等"),
    ("common_coin_silver", "银魂币 ×1", "货币（10 银 = 1 金）"),
    ("common_coin_copper", "铜魂币 ×1", "货币（10 铜 = 1 银）"),
    ("common_ring_crystal", "魂环结晶 ×1", "悬赏与合成的珍贵材料，可用于挑战令 / 魂骨打造"),
    ("common_bone_shard", "魂骨碎片 ×1", "集齐 5 枚右键锻造 1 块魂骨"),
    ("common_awaken_stone", "武魂觉醒石 ×1", "未觉醒时右键进入武魂觉醒流程；已觉醒会返还"),
    ("common_badge", "魂师徽章 ×1", "右键快速修炼一次（受修炼冷却与等级上限限制）"),
    ("common_power_potion", "魂力药剂 ×1", "右键修为 +10（受当前魂环上限限制，满则退回）"),
    ("common_fairy_herb", "仙草·绮罗郁金香 ×1", "右键修为 +30 并获得护盾/再生（受当前上限限制）"),
    ("common_heal_potion", "疗伤药 ×1", "右键回复生命并清除中毒 / 凋零"),
    ("common_antidote", "解毒剂 ×1", "右键清除中毒、反胃、虚弱并给予短暂再生"),
    ("common_storage_ring", "储物戒 ×1", "右键获得一个潜影盒用于扩展储物"),
    ("common_tangmen_bolt", "唐门诸葛神弩箭匣 ×1", "右键连发 8 支诸葛神弩箭"),
]
RINGS = [
    ("ring_1", "十年魂环 ×1（白色）", "右键吸收，占据下一个魂环位（需魂力 ≥ 下一环位 × 10）"),
    ("ring_2", "百年魂环 ×1（黄色）", "右键吸收，占据下一个魂环位"),
    ("ring_3", "千年魂环 ×1（紫色）", "右键吸收，占据下一个魂环位"),
    ("ring_4", "万年魂环 ×1（黑色）", "右键吸收，占据下一个魂环位"),
    ("ring_5", "十万年魂环 ×1（红色）", "右键吸收，占据下一个魂环位（第 5~10 环推荐）"),
]


def skill_name(w, s):
    p = os.path.join(GAME, "items", "refund", f"skill_{w}_{s}.mcfunction")
    txt = open(p, encoding="utf-8").read()
    m = re.search(r'"text":"(第[^"]*魂技[^"]+)"', txt)
    return m.group(1) if m else f"第{s}魂技"


# ---------- 页面构建 ----------
PAGES = {}  # key -> (标题, [行文本列表], markdown 行列表)


def page_add(page, line, md_line=None):
    PAGES[page]["lines"].append(line)
    if md_line:
        PAGES[page]["md"].append(md_line)


def new_page(key, title, subtitle):
    PAGES[key] = {"title": title, "lines": [plain("===== " + title + " =====", "gold", True),
                                            plain(subtitle, "gray", False)], "md": ["## " + title, "", subtitle, ""]}


def h(page, text):
    page_add(page, plain("§ " + text, "yellow", True), "### " + text)
    PAGES[page]["md"].append("")


def info(page, text, color="gray"):
    page_add(page, plain(text, color), "> " + text)


def cheat(page, cmd, desc, hover=None):
    line = button_row(cmd, f"{cmd}  ➜  {desc}", hover or desc)
    page_add(page, line, f"- `{cmd}` — {desc}")
    PAGES[page]["md"][-1] = f"- `{cmd}` — {desc}"
    # 让下一条条目与上一条之间在 markdown 里保持列表连续性
    PAGES[page]["md"].append("")


# ---------------- 目录页 ----------------
DIR_ITEMS = [
    ("① 基础开关 · 魂技 · 觉醒/指定武魂", "basic", "武魂开关、释放魂技、补领与 16 武魂直接切换", "aqua"),
    ("② 魂技令牌大全（160 条）", "skills", "16 武魂 × 10 魂技令牌补发，右键可释放对应魂技", "aqua"),
    ("③ 道具 · 魂环 · 魂骨 · 挑战令", "items", "货币/药剂/魂环/魂骨与 13 种 Boss 挑战令补领", "aqua"),
    ("④ Boss 挑战（一）魂兽与武魂殿", "boss1", "泰坦巨猿 / 天青牛蟒 / 冰碧帝皇蝎 / 深海魔鲸王 / 胡列娜 / 邪月 / 焱", "red"),
    ("⑤ Boss 挑战（二）强者与教皇", "boss2", "古榕 / 唐昊 / 波塞西 / 唐晨 / 唐三 / 比比东 + 战场自救", "red"),
    ("⑥ 杀戮之都 · 悬赏 · 里程碑", "shalu", "竞技场、百胜、玄天功、悬赏、里程碑、探索、PvP", "dark_red"),
    ("⑦ 地标传送（42 处）", "tp", "全部 /function douluo:tp/<地标> 一键传送", "green"),
    ("⑧ 等级 · 修为 · 魂环 · 冷却", "level", "直接改等级/修为/魂力/魂环与清冷却", "light_purple"),
    ("⑨ NPC 对话 · 赠礼 · 魂兽 · 系统", "npc", "触发 NPC 对话与赠礼、/douluo_beast 魂兽指令、系统维护", "gold"),
]


def build_all():
    # ---------------- basic ----------------
    new_page("basic", "作弊指令 · 基础开关与觉醒", "点击任意一行即可执行该指令；执行后界面关闭属正常现象，按 J 可重新打开上一次界面。")
    h("basic", "一、武魂开关与魂技（对应 G 键 / 数字键 1~9、0）")
    cheat("basic", "/trigger dl_trigger set 31", "开启 / 收回武魂（等同按 G 键；魂环与武魂一同出现 / 收起）", "切换武魂开关")
    cheat("basic", "/function douluo:gameplay/wuhun/toggle", "开启 / 收回武魂（函数入口，与 G 键完全相同）")
    cheat("basic", "/function douluo:gameplay/wuhun/on", "强制开启当前武魂（不看是否已开启，不切换）")
    cheat("basic", "/function douluo:gameplay/wuhun/off", "强制收回武魂：卸下模型/武器、收起魂环、解除附体效果")
    cheat("basic", "/function douluo:gameplay/possess/on", "旧版「附体」入口：等同 wuhun/toggle（开 / 关切换）")
    cheat("basic", "/function douluo:gameplay/possess/end", "旧版「附体」入口：强制收回武魂（等同 wuhun/off）")
    cheat("basic", "/function douluo:gameplay/zhen/on", "旧版「真身」入口：等同 wuhun/toggle（开 / 关切换）")
    cheat("basic", "/function douluo:gameplay/zhen/end", "旧版「真身」入口：强制收回武魂（等同 wuhun/off）")
    for i in range(1, 11):
        key = str(i) if i < 10 else "0"
        need = "（需九环圆满神技）" if i == 10 else ""
        cheat("basic", f"/trigger dl_trigger set {40 + i}", f"释放当前武魂第 {i} 魂技{need}（等同按数字键 {key}）")
    for i in range(1, 11):
        cheat("basic", f"/function douluo:gameplay/skills/cast_{i}", f"释放当前武魂第 {i} 魂技（函数入口）")
    h("basic", "二、补领 · 面板 · 修炼 · 说明")
    cheat("basic", "/trigger dl_trigger set 10", "打开魂师面板（UI 界面，等同按 C 键）")
    cheat("basic", "/trigger dl_trigger set 11", "补领《斗罗大陆任务书》（FTB 任务书，右键打开）")
    cheat("basic", "/trigger dl_trigger set 12", "未觉醒时获得 1 枚武魂觉醒石；已觉醒只提示")
    cheat("basic", "/trigger dl_trigger set 13", "打开《魂师玩法说明》界面")
    cheat("basic", "/trigger dl_trigger set 14", "查看各地势力 NPC 坐标列表（打开 NPC 列表界面）")
    cheat("basic", "/trigger dl_trigger set 30", "立刻修炼一次（等同面板「修炼」按钮，受冷却与上限限制）")
    cheat("basic", "/function douluo:gameplay/items/give_book", "直接获得 1 本《斗罗大陆任务书》")
    cheat("basic", "/function douluo:gameplay/items/give_awaken", "未觉醒时获得 1 枚武魂觉醒石；已觉醒提示已觉醒")
    cheat("basic", "/function douluo:gameplay/panel/use", "用文本形式打开魂师面板（旧版面板，UI 面板按 C）")
    cheat("basic", "/function douluo:gameplay/meditate/use", "立刻修炼一次（受冷却、觉醒状态、等级上限限制）")
    h("basic", "三、觉醒方向（仅在觉醒选择界面中有效）")
    for t, name in [(1, "强攻系"), (2, "敏攻系"), (3, "控制系"), (4, "辅助系"), (5, "食物系")]:
        cheat("basic", f"/trigger dl_trigger set {t}", f"觉醒选择时选「{name}」并随机觉醒对应系别武魂（需处于觉醒选择状态）")
    for t, name in [(1, "强攻系"), (2, "敏攻系"), (3, "控制系"), (4, "辅助系"), (5, "食物系")]:
        cheat("basic", f"/function douluo:gameplay/awaken/choose_{t}", f"直接选「{name}」随机觉醒（无需觉醒石与冷却）")
    cheat("basic", "/function douluo:gameplay/awaken/menu", "重新打开武魂觉醒方向菜单（已觉醒角色慎用，正常建议用 grant_N 切换）")
    h("basic", "四、直接指定武魂（16 条，切换并发一套初始物品）")
    info("basic", "说明：grant_N 直接觉醒/切换为指定武魂，并发放 魂师徽章×1、魂力药剂×2；不会自动写武魂方向。执行后按 G 开启武魂。")
    for w in range(1, 17):
        cheat("basic", f"/function douluo:gameplay/awaken/grant_{w}", f"觉醒 / 切换为「{WUHUN[w]}」（编号 {w}）并发初始物品")
    page_add("basic", nav(), "")
    # ---------------- skills ----------------
    new_page("skills", "作弊指令 · 魂技令牌大全", "点击任意一行发放对应魂技令牌；令牌为旧版右键释放方式（数字键 1~9/0 直接释放不受影响）。")
    h("skills", "一、释放魂技与补发令牌")
    for i in range(1, 11):
        cheat("skills", f"/function douluo:gameplay/skills/cast_{i}", f"直接释放当前武魂第 {i} 魂技（检查魂环、冷却、魂力）")
    cheat("skills", "/function douluo:gameplay/skills/unlock", "按当前已吸收魂环数补发对应槽位魂技令牌（不改变魂环数量）")
    for i in range(1, 11):
        cheat("skills", f"/function douluo:gameplay/items/refund/skill_{i}", f"获得当前武魂第 {i} 魂技令牌（右键释放）")
    h("skills", "二、指定武魂 × 槽位魂技令牌（16 武魂 × 10 = 160 条）")
    for w in range(1, 17):
        for s in range(1, 11):
            nm = skill_name(w, s)
            cheat("skills", f"/function douluo:gameplay/items/refund/skill_{w}_{s}",
                  f"发放「{WUHUN[w]} · {nm}」令牌（右键可释放该魂技）")
    page_add("skills", nav(), "")
    # ---------------- items ----------------
    new_page("items", "作弊指令 · 道具 · 魂环 · 魂骨 · 挑战令", "点击任意一行即可把对应物品发到背包。")
    h("items", "一、货币 · 魂环 · 材料 · 药剂")
    for key, name, desc in COMMON_ITEMS:
        cheat("items", f"/function douluo:gameplay/items/refund/{key}", f"获得 {name}：{desc}")
    cheat("items", "/function douluo:gameplay/items/give_book", "获得《斗罗大陆任务书》×1（FTB 任务书）")
    h("items", "二、魂环（右键吸收，占据下一环位）")
    for key, name, desc in RINGS:
        cheat("items", f"/function douluo:gameplay/items/refund/{key}", f"获得 {name}：{desc}")
    h("items", "三、魂骨 · 悬赏令")
    cheat("items", "/function douluo:gameplay/items/refund/cmd_2221", "获得 悬赏令 ×1：右键接取当前等级对应的击杀悬赏")
    cheat("items", "/function douluo:gameplay/items/refund/cmd_2222", "获得 魂骨 ×1：右键融入体内（已融合会返还）")
    cheat("items", "/function douluo:gameplay/items/forge_soulbone", "直接获得 魂骨 ×1（跳过 5 枚魂骨碎片材料）")
    cheat("items", "/function douluo:gameplay/items/equip_soulbone", "直接融合一块魂骨：立刻获得永久抗性提升 I + 力量 I")
    h("items", "四、Boss 挑战令（13 种；正常玩法是去对应地点右键使用）")
    for key, name, loc, lv, use_loc, reward in BOSSES:
        need = f"需魂力 {lv} 级" + ("＋百胜资格" if key == "tang_chen" else "")
        cheat("items", f"/function douluo:gameplay/items/refund/bt_{key}", f"获得「{name}挑战令」：{need}，在 {use_loc} 右键使用；击败奖励：{reward}")
    page_add("items", nav(), "")
    # ---------------- boss pages ----------------
    def build_boss_page(page, title, sub, bosses):
        new_page(page, title, sub)
        for idx, (key, name, loc, lv, use_loc, reward) in enumerate(bosses):
            gate = f"需魂力 {lv} 级" + ("＋百胜资格" if key == "tang_chen" else "")
            h(page, f"◆ {name}｜{loc}｜{gate}｜奖励：{reward}")
            cheat(page, f"/trigger dl_trigger set {BOSS_TRIG[key]}",
                  f"发起正规挑战入口：校验已觉醒 / 魂力 {lv} 级 / 战场空闲后进入「{name}」Boss 战场")
            cheat(page, f"/function douluo:gameplay/boss/arena_enter_{key}",
                  f"强制进入「{name}」Boss 战场（绕过等级 / 觉醒 / 占用校验；20 tick 准备 + 70 tick 保护期后生成 Boss）")
            cheat(page, f"/function douluo:gameplay/boss/do_{key}",
                  f"绕过等级 / 地点 / 挑战令，直接在自己面前召唤「{name}」（正常掉落与奖励）")
            cheat(page, f"/function douluo:gameplay/boss/reward_{key}",
                  f"直接领取讨伐「{name}」奖励：{reward}（可重复刷）")
            cheat(page, f"/function douluo:gameplay/boss/arena_leave_{key}",
                  f"强制结束「{name}」战场：解除占用、清除 Boss 与模型，并把参战玩家传送回对应地点")
        page_add(page, nav(), "")

    build_boss_page("boss1", "作弊指令 · Boss 挑战（一）", "魂兽系与武魂城三人组：泰坦巨猿 / 天青牛蟒 / 冰碧帝皇蝎 / 深海魔鲸王 / 胡列娜 / 邪月 / 焱。", BOSSES[:7])
    build_boss_page("boss2", "作弊指令 · Boss 挑战（二）", "强者与教皇：古榕 / 唐昊 / 波塞西 / 唐晨 / 唐三 / 比比东。", BOSSES[7:])
    # boss2 追加战场管理
    h("boss2", "◆ Boss 战场管理 / 卡死自救")
    cheat("boss2", "/function douluo:gameplay/boss/arena_reset", "清空 Boss 战场维度内所有 Boss、模型与锚点，移除 dl_in_arena 标记并把占用/阶段/计时/重试全部归零（不负责传送玩家）")
    cheat("boss2", "/function douluo:gameplay/boss/arena_watch", "立刻执行一次战场巡检：自动清理无人占用的残留战场，并把误留战场的玩家送回主世界")
    cheat("boss2", "/function douluo:gameplay/boss/arena_leave_stray", "把没有 dl_in_arena 标记却身处 Boss 战场的玩家传回主世界小镇 (1150, 88, -2981)")
    cheat("boss2", "/scoreboard players set #arena dl_arena_busy 0", "强制解除「另一场 Boss 挑战正在进行」的占用标记（卡住时使用）")
    cheat("boss2", "/execute in douluo:boss_arena run tp @s 0.5 26 0.5 0 0", "直接跨维度传送到 Boss 战场中心（注意战场保护，需自行离开）")
    cheat("boss2", "/execute in minecraft:overworld run tp @s 3584 101 896 180 0", "强制返回主世界比比东旁")
    cheat("boss2", "/function douluo:gameplay/boss/arena_grace_done", "立刻执行一次战场保护期结束检查（内部状态机，调试用）")
    page_add("boss2", nav(), "")
    # ---------------- shalu ----------------
    new_page("shalu", "作弊指令 · 杀戮之都 · 悬赏 · 里程碑", "杀戮之都入口广场 (0,40,338)，地狱杀戮场 (0.5,40,42)，黑市 (-249,40,259)。")
    h("shalu", "一、杀戮之都 · 进出与传送")
    cheat("shalu", "/function douluo:shalu/enter", "完整进入流程：撤销喝酒进度、清除发光、播放转场并传送到杀戮之都入口广场")
    cheat("shalu", "/function douluo:shalu/leave", "离开杀戮之都，回到入口小镇 (1150,88,-2981) 并恢复正常状态")
    cheat("shalu", "/function douluo:shalu/tp_enter", "直接传送到杀戮之都入口广场 (0,40,338)（无转场）")
    cheat("shalu", "/function douluo:shalu/help", "打开《杀戮之都 · 生存指引》界面")
    cheat("shalu", "/function douluo:gameplay/shalu/tp_arena", "杀戮之都内快捷传送到地狱杀戮场 (0.5,40,42)")
    cheat("shalu", "/function douluo:gameplay/shalu/tp_market", "杀戮之都内快捷传送到黑市门前 (-249,40,259)")
    cheat("shalu", "/function douluo:gameplay/shalu/tp_plaza", "杀戮之都内快捷传送回入口广场 (0.5,40,336)")
    h("shalu", "二、竞技场与百胜")
    cheat("shalu", "/trigger dl_trigger set 110", "模拟司仪报名初级竞技场（同 start_t1，需在杀戮之都且场地空闲）")
    cheat("shalu", "/trigger dl_trigger set 111", "模拟司仪报名中级竞技场（同 start_t2）")
    cheat("shalu", "/trigger dl_trigger set 112", "模拟司仪报名高级竞技场（同 start_t3）")
    cheat("shalu", "/trigger dl_trigger set 113", "查看百胜战绩与百胜资格状态（同 shalu/progress）")
    cheat("shalu", "/function douluo:gameplay/shalu/start_t1", "直接报名初级竞技场「血奴」（需身处杀戮之都、场地空闲，不扣物品）")
    cheat("shalu", "/function douluo:gameplay/shalu/start_t2", "直接报名中级竞技场「血斗士」")
    cheat("shalu", "/function douluo:gameplay/shalu/start_t3", "直接报名高级竞技场「血修罗」")
    cheat("shalu", "/function douluo:gameplay/shalu/progress", "显示当前百胜战绩与资格状态")
    cheat("shalu", "/function douluo:gameplay/shalu/arena_abort", "中止当前竞技场挑战：清除对手与模型、解除占用（不计胜场）")
    cheat("shalu", "/function douluo:gameplay/shalu/arena_watch", "立刻执行一次竞技场巡检（离场/倒地自动中止，可手动调用）")
    cheat("shalu", "/function douluo:gameplay/shalu/spawn_t1", "调试：在当前位置生成初级竞技场对手「血奴」及模型/锚点（不登记占用）")
    cheat("shalu", "/function douluo:gameplay/shalu/spawn_t2", "调试：生成中级对手「血斗士」及模型/锚点")
    cheat("shalu", "/function douluo:gameplay/shalu/spawn_t3", "调试：生成高级对手「血修罗」及模型/锚点")
    cheat("shalu", "/tag @s add dl_hundred", "直接获得杀戮之都「百胜」资格（只加资格，不发奖励）")
    cheat("shalu", "/function douluo:gameplay/shalu/hundred", "直接结算百胜：杀神称号 + 成就 + 200 金魂币 + 10 魂环结晶（可重复触发）")
    cheat("shalu", "/scoreboard players set @s dl_shalu_kills 100", "把杀戮之都/斗魂场累计胜场设为 100；下一秒自动触发百胜奖励")
    cheat("shalu", "/function douluo:gameplay/shalu/reward_t1", "直接领取初级竞技场奖励：5 金魂币")
    cheat("shalu", "/function douluo:gameplay/shalu/reward_t2", "直接领取中级竞技场奖励：12 金魂币")
    cheat("shalu", "/function douluo:gameplay/shalu/reward_t3", "直接领取高级竞技场奖励：25 金魂币 + 1 魂环结晶")
    h("shalu", "三、玄天功 · 悬赏 · 里程碑 · 探索 · PvP")
    cheat("shalu", "/tag @s add dl_xuantian", "永久习得玄天功：每次修炼修为 +5，修炼冷却降为 2 秒")
    cheat("shalu", "/tag @s remove dl_xuantian", "移除玄天功（恢复普通修炼 +1 修为 / 4 秒冷却）")
    cheat("shalu", "/function douluo:gameplay/bounty/tier_0", "直接接取 0 阶悬赏：击杀 6 名敌人 → 15 金魂币 + 1 魂环结晶（不消耗悬赏令）")
    cheat("shalu", "/function douluo:gameplay/bounty/tier_1", "直接接取 1 阶悬赏：击杀 10 名敌人 → 25 金魂币 + 2 魂环结晶")
    cheat("shalu", "/function douluo:gameplay/bounty/tier_2", "直接接取 2 阶悬赏：击杀 15 名敌人 → 40 金魂币 + 3 魂环结晶")
    cheat("shalu", "/function douluo:gameplay/bounty/accept", "接取悬赏（等价右键悬赏令：按等级随机抽一档悬赏）")
    cheat("shalu", "/function douluo:gameplay/bounty/check", "立刻检查当前悬赏击杀数，达标则自动结算")
    cheat("shalu", "/function douluo:gameplay/bounty/complete", "立刻完成当前已接取的悬赏并发放对应金魂币 / 魂环结晶")
    cheat("shalu", "/function douluo:gameplay/bounty/bonus", "直接领取「悬赏达人」额外奖励：3 魂环结晶（清零已完成悬赏次数）")
    cheat("shalu", "/function douluo:gameplay/milestones/k10", "直接领取 10 击杀里程碑：15 金魂币 + 成就")
    cheat("shalu", "/function douluo:gameplay/milestones/k50", "直接领取 50 击杀里程碑：50 金魂币 + 3 魂环结晶 + 成就")
    cheat("shalu", "/function douluo:gameplay/milestones/k200", "直接领取 200 击杀里程碑：200 金魂币 + 10 魂环结晶 + 成就")
    cheat("shalu", "/function douluo:gameplay/visit/m10", "直接领取「探索 10 个区域」成就")
    cheat("shalu", "/function douluo:gameplay/visit/m20", "直接领取「探索 20 个区域」成就")
    cheat("shalu", "/function douluo:gameplay/visit/m42", "直接领取「踏遍全部 42 个区域」成就")
    cheat("shalu", "/function douluo:gameplay/pvp/on", "开启 PvP 标记（仅天斗大斗魂场与杀戮之都生效）")
    cheat("shalu", "/function douluo:gameplay/pvp/off", "关闭自己的 PvP 标记")
    cheat("shalu", "/function douluo:gameplay/pvp/peace", "加入和平队伍并打上和平标记（强制和平模式）")
    page_add("shalu", nav(), "")
    # ---------------- tp ----------------
    new_page("tp", "作弊指令 · 地标传送（42 处）", "全部为 /function douluo:tp/<地标>，点击即把自己传送到对应地标；括号内为落点坐标。")
    for gi, (gname, lst) in enumerate(TP_LIST, 1):
        h("tp", f"{['一', '二', '三'][gi - 1]}、{gname}")
        for key, name, coord in lst:
            cheat("tp", f"/function douluo:tp/{key}", f"传送到「{name}」({coord})")
    page_add("tp", nav(), "")
    # ---------------- level ----------------
    new_page("level", "作弊指令 · 等级 · 修为 · 魂环 · 冷却", "直接改计分板或用函数增加修为；改完等级建议执行一次 level/check。")
    h("level", "一、修为与等级")
    for n in (1, 5, 10, 30, 60):
        cheat("level", f"/function douluo:gameplay/train/gain_{n}", f"直接增加 {n} 点修为（自动连续升级；受当前魂环等级上限限制）")
    cheat("level", "/function douluo:gameplay/level/check", "立刻按当前 dl_power 刷新境界、上限、HUD 与属性提示")
    cheat("level", "/scoreboard players set @s dl_power 99", "把魂力等级设为 99 级（封号斗罗；建议随后执行 level/check）")
    cheat("level", "/scoreboard players set @s dl_power 40", "把魂力等级设为 40 级（魂宗；等几 tick 自动解锁飞行）")
    cheat("level", "/scoreboard players set @s dl_power 30", "把魂力等级设为 30 级（魂尊）")
    cheat("level", "/scoreboard players set @s dl_power 20", "把魂力等级设为 20 级（大魂师）")
    cheat("level", "/scoreboard players set @s dl_power 10", "把魂力等级设为 10 级（满足吸收第一魂环的最低等级）")
    cheat("level", "/scoreboard players set @s dl_power 1", "把魂力等级重置为 1 级")
    cheat("level", "/scoreboard players set @s dl_exp 999", "把当前修为进度设高；下次结算修为时按当前等级连升（受 dl_cap 上限限制）")
    cheat("level", "/scoreboard players set @s dl_exp 0", "清空当前修为进度（不清等级）")
    cheat("level", "/scoreboard players set @s dl_mana 218", "把当前魂力回满到 218（99 级上限；其他等级为 20 + 等级×2）")
    cheat("level", "/scoreboard players set @s dl_mana 0", "清空当前魂力（用于测试魂力不足 / 附体自动解除）")
    h("level", "二、魂环与武魂编号")
    cheat("level", "/scoreboard players set @s dl_rings 9", "直接把魂环数设为 9（仅在 dl_power ≥ 90 时不会被自动回退；不写各环品质档）")
    cheat("level", "/scoreboard players set @s dl_rings 3", "直接把魂环数设为 3（需 dl_power ≥ 30，否则每秒被 fix_illegal_rings 回退）")
    info("level", "魂环品质档 dl_ring1~dl_ring9：1=十年(白) 2=百年(黄) 3=千年(紫) 4=万年(黑) 5=十万年(红)。示例：")
    for i in range(1, 6):
        cheat("level", f"/scoreboard players set @s dl_ring{i} {min(i, 5)}", f"把第 {i} 环品质档设为 {min(i, 5)}（{['', '十年·白', '百年·黄', '千年·紫', '万年·黑', '十万年·红'][min(i, 5)]}）")
    cheat("level", "/scoreboard players set @s dl_wuhun 6", "把当前武魂编号直接设为 6（六翼天使）；1~16 对应 5.1 表；只改编号不补发物品，改完按 G 或 wuhun/on 生效")
    cheat("level", "/function douluo:gameplay/player/fix_illegal_rings", "立刻手动校正非法魂环数：把超过 floor(魂力/10) 的魂环回退到合法数量并清空多余环位品质档")
    h("level", "三、魂骨 · 冷却 · 击杀/探索计数")
    cheat("level", "/scoreboard players set @s dl_bone 0", "重置「已融合魂骨」标记，可再次右键融合魂骨（抗性/力量 I 不会叠加）")
    for i in range(1, 11):
        cheat("level", f"/scoreboard players set @s dl_cd_skill{i} 0", f"清除第 {'一二三四五六七八九十'[i - 1]}魂技冷却（可立刻再放）")
    cheat("level", "/scoreboard players set @s dl_cd_meditate 0", "清除修炼冷却")
    cheat("level", "/scoreboard players set @s dl_cd_possess 0", "清除旧版附体冷却计分项（兼容保留）")
    cheat("level", "/scoreboard players set @s dl_cd_true 0", "清除旧版武魂真身冷却计分项（兼容保留）")
    cheat("level", "/scoreboard players set @s dl_mob_kills 999", "把累计击杀设为 999：触发 10/50/200 击杀里程碑，并让已接取的悬赏立刻完成")
    cheat("level", "/scoreboard players set @s dl_visited 42", "把已探索区域数设为 42；下次区域检测触发探索成就")
    cheat("level", "/scoreboard players set @s dl_bounty_done 4", "把已完成悬赏次数设为 4；再完成 1 次悬赏即触发「悬赏达人」额外奖励")
    cheat("level", "/scoreboard players set @s dl_direction 1", "把武魂方向设为强攻系（配合 grant_N 使用；2 敏攻 3 控制 4 辅助 5 食物）")
    page_add("level", nav(), "")
    # ---------------- npc ----------------
    new_page("npc", "作弊指令 · NPC · 魂兽 · 系统", "触发 NPC 对话/赠礼、模组魂兽指令与系统维护函数。")
    h("npc", "一、剧情 NPC 对话触发（/trigger dl_trigger set 51~76）")
    for t, name in NPCS:
        cheat("npc", f"/trigger dl_trigger set {t}", f"直接触发「{name}」的对话界面（等同靠近后点击「对话」）")
    h("npc", "二、NPC 一次性服务赠礼（trigger 100~109，可重复领取）")
    for t, name, gift in GIFTS:
        cheat("npc", f"/trigger dl_trigger set {t}", f"领取「{name}」的赠礼/服务：{gift}")
    h("npc", "三、模组魂兽指令（/douluo_beast）")
    cheat("npc", "/douluo_beast list", "列出当前已生成的魂兽（种类、数量、位置）")
    cheat("npc", "/douluo_beast clear", "清除当前世界全部自然生成的魂兽")
    for key, name in BEASTS:
        cheat("npc", f"/douluo_beast spawn {key}", f"在准星所指位置生成一只「{name}」（带真实碰撞体积与精模）")
    h("npc", "四、玩法说明 · 修复 · 系统维护")
    cheat("npc", "/function douluo:gameplay/help", "打开《斗罗大陆 · 魂师玩法》说明界面")
    cheat("npc", "/function douluo:help", "在聊天栏列出全部 42 条地标传送指令")
    cheat("npc", "/function douluo:shalu/help", "打开《杀戮之都 · 生存指引》界面")
    cheat("npc", "/function douluo:gameplay/setup/npc_list", "打开各地势力 NPC 坐标列表界面")
    cheat("npc", "/function douluo:gameplay/global/second_tick", "立刻执行一次每秒全局逻辑（难度校正、悬赏结算、Boss 胜利检测、NPC 补全、战场检查等）")
    cheat("npc", "/function douluo:gameplay/story/ensure_titan_ape", "修复星斗大森林中心湖的泰坦巨猿（去重、校正模型 CMD/缩放，缺失则补建）")
    cheat("npc", "/function douluo:gameplay/story/ensure_azure_bull_python", "修复星斗大森林中心湖的天青牛蟒（去重、校正模型 CMD/缩放，缺失则补建）")
    cheat("npc", "/function douluo:gameplay/story/dedupe_giants_load", "读档时对中心湖泰坦巨猿/天青牛蟒的 marker、模型、名牌去重并校正为标准模型")
    cheat("npc", "/function douluo:gameplay/story/migrate_v14_giants", "清理旧存档里没有 dl_v15 标签的旧版泰坦巨猿/天青牛蟒 marker、模型与名牌")
    info("npc", "其他剧情 NPC 可用 /function douluo:gameplay/story/ensure_<key> 单独修复补建，<key> 取：bi_dong、tang_san、tang_hao、bo_sai_xi、tang_chen、hu_lie_na、xie_yue、yan、gu_rong、qian_renxue、xiao_wu、dai_mubai、zhu_zhuqing、ning_rongrong、oscar、ma_hongjun、yu_xiaogang、du_gu_bo、chen_xin、titan_ape、azure_bull_python、ice_scorpion、deep_sea_whale、shalu_broker、shalu_emcee、shalu_guide。")
    page_add("npc", nav(), "")
    # ---------------- 目录页 ----------------
    dir_lines = [
        plain("===== 斗罗大陆 · 作弊指令大全 =====", "gold", True),
        plain("本册收录数据包与模组的全部玩家可用作弊 / 快捷指令，每条都写明作用；点击分类按钮进入子页，子页内每一行都可以直接点击执行对应指令。", "white"),
        plain("使用提示：单人需在创建世界时开启「允许作弊」，联机需 OP 权限；执行命令后界面关闭属正常，按 J 可重新打开上一次界面。", "gray"),
    ]
    md_dir = ["# 斗罗大陆 · 作弊指令大全", ""]
    for label, key, desc, color in DIR_ITEMS:
        dir_lines.append(buttons_row([(f"[{label}]", f"/function douluo:gameplay/help_cheats/{key}", desc, color)]))
        btns = []
        md_dir.append(f"- **{label}** — {desc}")
    dir_lines.append(buttons_row([
        ("[返回玩法说明]", "/function douluo:gameplay/help", "打开魂师玩法说明", "gold"),
        ("  [杀戮之都指引]", "/function douluo:shalu/help", "打开杀戮之都生存指引", "dark_red"),
    ]))
    os.makedirs(OUT_DIR, exist_ok=True)
    for key, pg in PAGES.items():
        # 每页末尾补一处醒目的返回导航
        with open(os.path.join(OUT_DIR, key + ".mcfunction"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(pg["lines"]) + "\n")
    with open(os.path.join(GAME, "help_cheats.mcfunction"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(dir_lines) + "\n")
    # markdown 汇总
    md = list(md_dir)
    md.append("")
    for label, key, desc, color in DIR_ITEMS:
        pg = PAGES[key]
        md.extend(pg["md"])
        md.append("")
    os.makedirs(os.path.dirname(MD_OUT), exist_ok=True)
    with open(MD_OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    return dir_lines


def validate():
    errs = []
    all_files = [os.path.join(GAME, "help_cheats.mcfunction")] + \
                [os.path.join(OUT_DIR, f) for f in os.listdir(OUT_DIR) if f.endswith(".mcfunction")]
    pat = re.compile(r"/function (douluo:[A-Za-z0-9_/\-]+)")
    for fp in all_files:
        lines = open(fp, encoding="utf-8").read().splitlines()
        if len(lines) > 390:
            errs.append(f"too many lines ({len(lines)}): {fp}")
        for i, l in enumerate(lines, 1):
            # 必须是合法 tellraw JSON
            if not l.startswith("tellraw @s "):
                errs.append(f"not tellraw {os.path.basename(fp)}:{i}")
                continue
            try:
                obj = json.loads(l[len("tellraw @s "):])
            except Exception as e:
                errs.append(f"bad json {os.path.basename(fp)}:{i}: {e}")
                continue
            # JSON 文本里若含换行符会破坏 mcfunction 单行格式
            if "\n" in l:
                errs.append(f"newline in line {os.path.basename(fp)}:{i}")
            for m in pat.finditer(l):
                rel = m.group(1)[len("douluo:"):]
                if rel.endswith("/") or "<" in l[m.start():m.start() + 60]:
                    continue  # 占位说明文本（如 /function douluo:tp/<地标>）不算真实调用
                cands = [os.path.join(FN, rel + ".mcfunction"), os.path.join(TP, rel + ".mcfunction")]
                if not any(os.path.exists(c) for c in cands):
                    errs.append(f"missing function douluo:{rel} in {os.path.basename(fp)}:{i}")
    # 检查 clickEvent 的 /function 路径（JSON 解析后）
    for fp in all_files:
        for i, l in enumerate(open(fp, encoding="utf-8").read().splitlines(), 1):
            txt = l[len("tellraw @s "):] if l.startswith("tellraw @s ") else ""
            for m in pat.finditer(txt):
                rel = m.group(1)[len("douluo:"):]
                if rel.endswith("/") or "<" in txt[m.start():m.start() + 60]:
                    continue
                cands = [os.path.join(FN, rel + ".mcfunction"), os.path.join(TP, rel + ".mcfunction")]
                if not any(os.path.exists(c) for c in cands):
                    errs.append(f"missing click function douluo:{rel} in {os.path.basename(fp)}:{i}")
    return errs


if __name__ == "__main__":
    dir_lines = build_all()
    errs = validate()
    print("dir lines:", len(dir_lines))
    for k, pg in PAGES.items():
        print(f"  {k}: {len(pg['lines'])} lines")
    if errs:
        print("VALIDATION ERRORS:")
        for e in errs[:40]:
            print("  ", e)
        raise SystemExit(1)
    print("ALL OK")