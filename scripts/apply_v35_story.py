# -*- coding: utf-8 -*-
"""V1.2.6 / v35 数据包增量构建：
1) 15 位新剧情 NPC 模型/ensure/扫描/提示/对话；
2) 五章主线《蚀魂暗线》状态机、永久分支与 4 个结局；
3) 酒馆老板血玛丽新 NPC 交互与「1 枚金魂币兑换血腥玛丽」；
4) 旧存档酒馆告示牌与旧村民清退；
5) load/help/help_cheats 增量接入。
只对既有数据包做带标记的增量写入，不运行旧全量生成器。
"""
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dl_data

DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
FUN = DP / "data" / "douluo" / "functions"
GAME = FUN / "gameplay"
STORY = GAME / "story"
STORYLINE = GAME / "storyline"
STORYLINE.mkdir(parents=True, exist_ok=True)

BEGIN = "# v35_story_begin"
END = "# v35_story_end"
# 1.20.1 告示牌 NBT 为 front_text.messages；旧版 Text1..4 字段在 1.20 会被忽略（告示牌显示空白）
TAVERN_SIGN_NBT = "{front_text:{messages:['{\"text\":\"▶ 玩法提示\",\"color\":\"dark_red\",\"bold\":true,\"italic\":false}','{\"text\":\"靠近酒馆老板\",\"color\":\"gray\",\"bold\":false,\"italic\":false}','{\"text\":\"用 1 枚金魂币换血腥玛丽\",\"color\":\"gray\",\"bold\":false,\"italic\":false}','{\"text\":\"在酒馆内饮下即可入城\",\"color\":\"dark_gray\",\"bold\":false,\"italic\":false}'],color:\"black\",has_glowing_text:0b},back_text:{messages:['','','',''],color:\"black\",has_glowing_text:0b},is_waxed:0b}"


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def comp(text, color="white", bold=False):
    return {"text": text, "color": color, "bold": bold, "italic": False}


def tell(text, color="white", bold=False):
    return f"tellraw @s {js(comp(text, color, bold))}"


def cond_tell(cond, text, color="white", bold=False):
    return f"execute {cond} run {tell(text, color, bold)}"


def btn_comp(label, trig, hover, color="yellow", bold=True):
    return {
        "text": label,
        "color": color,
        "bold": bold,
        "italic": False,
        "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {trig}"},
        "hoverEvent": {"action": "show_text", "contents": {"text": hover, "italic": False}},
    }


def btn(label, trig, hover, color="yellow"):
    return f"tellraw @s [{js(btn_comp(label, trig, hover, color))}]"


def cond_btn(cond, label, trig, hover, color="yellow"):
    return f"execute {cond} run {btn(label, trig, hover, color)}"


def btn_cmd(label, command, hover, color="yellow"):
    c = {
        "text": label,
        "color": color,
        "bold": True,
        "italic": False,
        "clickEvent": {"action": "run_command", "value": command},
        "hoverEvent": {"action": "show_text", "contents": {"text": hover, "italic": False}},
    }
    return f"tellraw @s [{js(c)}]"


def write(rel_path, lines, prefix=True):
    p = FUN / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    text = (lines.strip("\n") if isinstance(lines, str) else "\n".join(lines)) + "\n"
    p.write_text(text, encoding="utf-8")
    return p


def item_give(key, count):
    item, cmd, name, color, lore, _ = dl_data.COMMON_ITEMS[key]
    name_json = js({"text": name, "italic": False, "color": color})
    assert "'" not in name and all("'" not in x for x in lore), "apostrophe in item name/lore"
    lore_json = ",".join("'" + js({"text": x, "italic": False, "color": "gray"}) + "'" for x in lore)
    return f"give @s {item}{{CustomModelData:{cmd},display:{{Name:'{name_json}',Lore:[{lore_json}]}}}} {count}"


def give_lines(*pairs):
    return [item_give(k, n) for k, n in pairs]


def title_cmd(kind, text, color="gold", bold=True, subtitle=None, sub_color="gray"):
    out = [f"title @s {kind} {js(comp(text, color, bold))}"]
    if subtitle is not None:
        out.append(f"title @s subtitle {js(comp(subtitle, sub_color, False))}")
    return out


BUTTON_STATUS = lambda: btn("[查看主线进度]", 15, "查看《蚀魂暗线》当前阶段与下一步目标", "aqua")

# ============================================================
# 一、15 位新 NPC 定义
# ============================================================
NPCS = [
    dict(key="tavern_bloody", name="血玛丽", full="酒馆老板·血玛丽", loc="杀戮之都入口·血腥玛丽酒馆",
         dim="minecraft:overworld", pos=(1137.5, 88.0, -3006.5), trig=120, talk="talk_tavern_bloody"),
    dict(key="shenghun_chief", name="老杰克", full="圣魂村村长·老杰克", loc="圣魂村",
         dim="minecraft:overworld", pos=(-1825, 66, 542), trig=121, talk="talk_chief"),
    dict(key="shenghun_courier", name="阿七", full="信使·阿七", loc="圣魂村·村口老树",
         dim="minecraft:overworld", pos=(-1819, 66, 540), trig=122, talk="talk_courier"),
    dict(key="nuoding_watchman", name="霍安", full="诺丁守夜人·霍安", loc="诺丁城",
         dim="minecraft:overworld", pos=(-2085, 68, 253), trig=123, talk="talk_watchman"),
    dict(key="suotuo_storyteller", name="柳三变", full="索托说书人·柳三变", loc="索托城",
         dim="minecraft:overworld", pos=(-487, 70, 377), trig=124, talk="talk_teller"),
    dict(key="shrek_gatekeeper", name="老周", full="史莱克门卫·老周", loc="史莱克学院",
         dim="minecraft:overworld", pos=(-491, 68, 671), trig=125, talk="talk_gatekeeper"),
    dict(key="xingdou_herbalist", name="阿萝", full="星斗采药姑娘·阿萝", loc="星斗小镇",
         dim="minecraft:overworld", pos=(714, 67, -56), trig=126, talk="talk_herbalist"),
    dict(key="lake_warden", name="石伯", full="星斗湖守林人·石伯", loc="星斗大森林·中心湖",
         dim="minecraft:overworld", pos=(1966, 71, 424), trig=127, talk="talk_warden"),
    dict(key="tiandou_captain", name="秦岳", full="天斗禁卫统领·秦岳", loc="天斗城",
         dim="minecraft:overworld", pos=(1353, 72, -1680), trig=128, talk="talk_captain"),
    dict(key="qibao_apothecary", name="青禾", full="七宝药庐侍女·青禾", loc="七宝琉璃宗·药庐",
         dim="minecraft:overworld", pos=(598, 84, -1693), trig=129, talk="talk_apothecary"),
    dict(key="wuhun_archivist", name="沈墨", full="武魂城档案官·沈墨", loc="武魂城",
         dim="minecraft:overworld", pos=(3572, 72, 1046), trig=130, talk="talk_archivist"),
    dict(key="pope_servant", name="陈伯", full="教皇殿扫地老仆·陈伯", loc="武魂城·教皇殿",
         dim="minecraft:overworld", pos=(3589, 101, 896), trig=131, talk="talk_servant"),
    dict(key="haishen_lampkeeper", name="海月", full="海神岛守灯巫女·海月", loc="海神岛",
         dim="minecraft:overworld", pos=(-3844, 118, 227), trig=132, talk="talk_lampkeeper"),
    dict(key="ice_scout", name="白霜", full="极北雪原斥候·白霜", loc="极北之地",
         dim="minecraft:overworld", pos=(2204, 92, -3198), trig=133, talk="talk_scout"),
    dict(key="shalu_spy", name="影七", full="杀戮密探·影七", loc="杀戮之都·黑市",
         dim="douluo:slaughter_city", pos=(-244, 40, 257), trig=134, talk="talk_spy"),
]
NPC_BY_KEY = {n["key"]: n for n in NPCS}


def fmt(v):
    if isinstance(v, float):
        if abs(v - round(v)) < 1e-9:
            return f"{v:.1f}"
        return repr(v)
    return str(v)


def text_display_snbt(text, sub, color="gold"):
    comp_obj = {"text": text, "color": color, "bold": True,
                "extra": [{"text": "\n" + sub, "color": "gray", "bold": False}]}
    s = js(comp_obj).replace("\\", "\\\\").replace("'", "\\'")
    return "'" + s + "'"


def ensure_lines(npc, cmd):
    key = npc["key"]
    dim = npc["dim"]
    x, y, z = npc["pos"]
    s = 1.0
    xs, ys, zs = fmt(x), fmt(y), fmt(z)
    my = fmt(y + 0.5 * s)
    ly = fmt(y + 1.85 + 0.35 * s)
    kp = f"dl_keep_v35_{key}"
    L = []
    if key == "tavern_bloody":
        # 清退旧版原版村民老板，并一次性修复旧存档告示牌
        L += [
            "execute in minecraft:overworld run kill @e[type=minecraft:villager,tag=shalu_bartender]",
            "execute in minecraft:overworld run kill @e[type=minecraft:villager,tag=shalu_bartender_old]",
            "execute in minecraft:overworld unless score #v35_tavern_fix dl_tmp matches 1 if block 1146 88 -2986 minecraft:oak_sign run data merge block 1146 88 -2986 " + TAVERN_SIGN_NBT,
            "execute in minecraft:overworld unless score #v35_tavern_fix dl_tmp matches 1 if block 1146 88 -2986 minecraft:oak_sign run scoreboard players set #v35_tavern_fix dl_tmp 1",
        ]
    L += [
        f"execute in {dim} positioned {xs} {ys} {zs} as @e[type=minecraft:marker,tag=dl_story_{key},sort=nearest,limit=1] run tag @s add {kp}",
        f"execute in {dim} run kill @e[type=minecraft:marker,tag=dl_story_{key},tag=!{kp}]",
        f"execute in {dim} run tag @e[type=minecraft:marker,tag={kp},tag=dl_story_{key}] remove {kp}",
        f"execute in {dim} positioned {xs} {ys} {zs} as @e[type=minecraft:item_display,tag=dl_story_model_{key},sort=nearest,limit=1] run tag @s add {kp}",
        f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=!{kp}]",
        f"execute in {dim} run tag @e[type=minecraft:item_display,tag={kp},tag=dl_story_model_{key}] remove {kp}",
        f"execute in {dim} run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_{key},limit=1] item.tag.CustomModelData set value {cmd}",
        f"execute in {dim} run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_{key},limit=1] transformation.scale set value [1.0f,1.0f,1.0f]",
        f"execute in {dim} positioned {xs} {ys} {zs} as @e[type=minecraft:text_display,tag=dl_story_name_{key},sort=nearest,limit=1] run tag @s add {kp}",
        f"execute in {dim} run kill @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=!{kp}]",
        f"execute in {dim} run tag @e[type=minecraft:text_display,tag={kp},tag=dl_story_name_{key}] remove {kp}",
        f"execute in {dim} positioned {xs} {ys} {zs} unless entity @e[type=minecraft:marker,tag=dl_story_{key},tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {{Tags:[\"dl_story_npc\",\"dl_story_{key}\",\"dl_v15\"]}}",
        f"execute in {dim} positioned {xs} {ys} {zs} unless entity @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=dl_v15,distance=..24] run summon minecraft:item_display {xs} {my} {zs} {{Tags:[\"dl_story_model\",\"dl_story_model_{key}\",\"dl_v15\"],item:{{id:\"minecraft:amethyst_shard\",Count:1b,tag:{{CustomModelData:{cmd}}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.0f,1.0f,1.0f]}},view_range:32.0f}}",
        f"execute in {dim} positioned {xs} {ys} {zs} unless entity @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=dl_v15,distance=..24] run summon minecraft:text_display {xs} {ly} {zs} {{Tags:[\"dl_story_name\",\"dl_story_name_{key}\",\"dl_v15\"],billboard:\"center\",alignment:\"center\",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:32.0f,text:{text_display_snbt(npc['name'], npc['loc'])}}}",
    ]
    return L


# ============================================================
# 二、主线基础函数
# ============================================================
def build_load_init():
    L = [
        "scoreboard players add @a dl_story 0",
        "scoreboard players add @a dl_story_choice1 0",
        "scoreboard players add @a dl_story_choice2 0",
        "scoreboard players add @a dl_story_path 0",
        "scoreboard players add @a dl_story_final 0",
        "scoreboard players add @a dl_story_end 0",
    ]
    write("gameplay/storyline/load_init.mcfunction", L)


def build_status():
    L = [
        "scoreboard players add @s dl_story 0",
        "scoreboard players add @s dl_story_choice1 0",
        "scoreboard players add @s dl_story_choice2 0",
        "scoreboard players add @s dl_story_path 0",
        "scoreboard players add @s dl_story_final 0",
        "scoreboard players add @s dl_story_end 0",
        tell("===== 主线 · 蚀魂暗线 =====", "gold", True),
    ]
    # 阶段目标
    stage_texts = {
        0: [("主线尚未开启：去圣魂村找村长·老杰克，或到杀戮之都入口小镇的酒馆找酒馆老板·血玛丽。", "gray")],
        1: [("第一章「血信」：到圣魂村村口找信使·阿七，接过染血密函。", "white")],
        3: [("第二章「星湖异动」：去星斗小镇找采药姑娘·阿萝。", "white")],
        4: [("去星斗湖找守林人·石伯。", "white")],
        5: [("第三章前奏「湖畔营地」：与石伯对话后清剿 3 名蚀魂卫。", "white")],
        6: [("回星斗湖向守林人·石伯复命。", "white")],
        7: [("第三章「天斗暗潮」：去天斗城找禁卫统领·秦岳。", "white")],
        9: [("第四章「教皇殿的阴影」：去武魂城找档案官·沈墨。", "white")],
        10: [("去武魂城教皇殿找扫地老仆·陈伯。", "white")],
        11: [("真相已明：在陈伯处选择你要走的道路（史莱克 / 武魂殿 / 杀戮之都 / 独行）。", "yellow")],
        12: [("终章「腥红之核」：去杀戮之都黑市找密探·影七。", "white")],
        13: [("击败蚀魂化身·夜溟（500 点生命）。", "red")],
        14: [("蚀魂化身已败：与影七对话，决定魂核的最终归属。", "yellow")],
    }
    for st, entries in stage_texts.items():
        for txt, col in entries:
            L.append(cond_tell(f"if score @s dl_story matches {st}", txt, col))
    # 阶段 2 分情况
    L.append(cond_tell("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]",
                       "第二章「暗鳞名单」：带着染血密函去诺丁城找守夜人·霍安。", "white"))
    L.append(cond_tell("if score @s dl_story matches 2 if entity @s[tag=dl_story_letter_shown]",
                       "第二章「暗鳞名单」：在诺丁城霍安处，选择密函抄本交给谁。", "white"))
    L.append(cond_tell("if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard]",
                       "去七宝琉璃宗药庐找侍女·青禾。", "white"))
    L.append(cond_tell("if score @s dl_story matches 8 if entity @s[tag=dl_story_qinghe_heard]",
                       "在七宝琉璃宗药庐，选择药庐失窃证据的去向。", "white"))
    # 已做选择摘要
    L += [
        cond_tell("if score @s dl_story_choice1 matches 1", "密函抄本：已交给史莱克学院（门卫老周）", "gray"),
        cond_tell("if score @s dl_story_choice1 matches 2", "密函抄本：已寄往武魂城档案库（沈墨）", "gray"),
        cond_tell("if score @s dl_story_choice1 matches 3", "密函抄本：留在自己手中", "gray"),
        cond_tell("if score @s dl_story_choice2 matches 1", "药庐证据：已交天斗皇室（秦岳）", "gray"),
        cond_tell("if score @s dl_story_choice2 matches 2", "药庐证据：已交七宝琉璃宗", "gray"),
        cond_tell("if score @s dl_story_choice2 matches 3", "药庐证据：已焚毁", "gray"),
        cond_tell("if score @s dl_story_path matches 1", "所选道路：史莱克并肩", "aqua"),
        cond_tell("if score @s dl_story_path matches 2", "所选道路：武魂殿内应", "aqua"),
        cond_tell("if score @s dl_story_path matches 3", "所选道路：借杀戮之都", "aqua"),
        cond_tell("if score @s dl_story_path matches 4", "所选道路：独行", "aqua"),
    ]
    # 结局
    L += [
        cond_tell("if score @s dl_story_end matches 1", "已达成结局①「破晓之盟」", "light_purple"),
        cond_tell("if score @s dl_story_end matches 2", "已达成结局②「武魂新序」", "light_purple"),
        cond_tell("if score @s dl_story_end matches 3", "已达成结局③「修罗新王」", "light_purple"),
        cond_tell("if score @s dl_story_end matches 4", "已达成结局④「自由之魂」", "light_purple"),
        cond_tell("if score @s dl_story matches 15", "主线《蚀魂暗线》已完结。你可以继续自由探索大陆，或回酒馆找血玛丽聊聊结局。", "gray"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/status.mcfunction", L)


def build_dispatch():
    L = []
    route = {
        200: "start", 201: "start_tavern", 202: "step1_get_letter", 203: "step2_decipher",
        204: "choice1_1", 205: "choice1_2", 206: "choice1_3",
        207: "step3_aruo", 208: "step4_shibo", 209: "start_camp_fight",
        210: "step7_qinyue", 211: "step8_qinghe", 212: "choice2_1", 213: "choice2_2", 214: "choice2_3",
        215: "step9_shenmo", 216: "step10_chenbo",
        217: "path_1", 218: "path_2", 219: "path_3", 220: "path_4",
        221: "start_final_boss", 223: "final_1", 224: "final_2", 225: "final_3",
        226: "tavern_buy", 227: "gift_shrek", 228: "gift_haishen", 229: "gift_ice", 230: "gift_wuhun",
    }
    for trig in sorted(route):
        L.append(f"execute if score @s dl_trigger matches {trig} run function douluo:gameplay/storyline/{route[trig]}")
    write("gameplay/storyline/dispatch.mcfunction", L)


def build_start():
    already = [
        tell("===== 主线 · 蚀魂暗线 =====", "gold", True),
        tell("你已经踏上了这条路，无需重新开启。", "gray"),
        tell("下一步目标可通过下方按钮查看。", "gray"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/already_started.mcfunction", already)
    apply_ = [
        "execute unless score @s dl_story matches 0 run function douluo:gameplay/storyline/already_started",
        cond_tell("if score @s dl_story matches 0", "===== 第一章 · 血信 =====", "gold", True),
        cond_tell("if score @s dl_story matches 0", "风雨欲来的夜晚，一封沾血的密函，把自由魂师的命运卷进了武魂殿高墙后的暗流。", "white"),
        cond_tell("if score @s dl_story matches 0", "老杰克塞给你一盏风灯：“村口老树下，信使阿七伤得很重。他手里那封信……你得替他送出去。”", "gray"),
        cond_tell("if score @s dl_story matches 0", "【任务】前往圣魂村村口老树，找到信使·阿七，接过染血密函。", "yellow"),
        "execute if score @s dl_story matches 0 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.1",
        "execute if score @s dl_story matches 0 run title @s title {\"text\":\"第一章 · 血信\",\"color\":\"gold\",\"bold\":true}",
        "execute if score @s dl_story matches 0 run title @s subtitle {\"text\":\"主线《蚀魂暗线》已开启\",\"color\":\"gray\"}",
        "execute if score @s dl_story matches 0 run scoreboard players set @s dl_story 1",
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/start_apply.mcfunction", apply_)
    write("gameplay/storyline/start.mcfunction", [
        "execute unless score @s dl_story matches 0 run function douluo:gameplay/storyline/already_started",
        cond_tell("if score @s dl_story matches 0", "老杰克望着村口的老树，叹了口气：“去吧。别让那封信白流了血。”", "gray"),
        "execute if score @s dl_story matches 0 run function douluo:gameplay/storyline/start_apply",
    ])
    write("gameplay/storyline/start_tavern.mcfunction", [
        "execute unless score @s dl_story matches 0 run function douluo:gameplay/storyline/already_started",
        cond_tell("if score @s dl_story matches 0", "血玛丽把擦好的酒杯往桌上一顿：“圣魂村最近来了个带血信的外乡人。你身上有魂师的味儿，去看看吧。”", "gray"),
        "execute if score @s dl_story matches 0 run function douluo:gameplay/storyline/start_apply",
    ])


def build_ch1_ch2():
    # step1 取信
    L = [
        "execute unless score @s dl_story matches 1 run " + tell("现在还不是处理血信的时候。", "gray"),
        cond_tell("if score @s dl_story matches 1", "===== 染血密函 =====", "gold", True),
        cond_tell("if score @s dl_story matches 1", "阿七靠在老树下，胸口缠着渗血的布条，一见你便抓住了你的手腕。", "white"),
        cond_tell("if score @s dl_story matches 1", "阿七：“这不是普通的追杀……他们穿白衣，却用着魂殿的秘法。名单上的人，都在诺丁、星斗、天斗和武魂城。”", "gray"),
        cond_tell("if score @s dl_story matches 1", "他把一封封口染血的密函塞进你怀里：“去诺丁城，找守夜人霍安。只有他认得信上的暗号。”", "gray"),
        cond_tell("if score @s dl_story matches 1", "【获得】染血密函（剧情物品，不占用背包）", "yellow"),
        "execute if score @s dl_story matches 1 run scoreboard players set @s dl_story 2",
        "execute if score @s dl_story matches 2 run playsound minecraft:item.book.page_turn master @s ~ ~ ~ 1 1",
        "execute if score @s dl_story matches 2 run title @s actionbar {\"text\":\"第二章 · 暗鳞名单\",\"color\":\"gold\"}",
        "execute if score @s dl_story matches 2 run " + tell("===== 第二章 · 暗鳞名单 =====", "gold", True),
        "execute if score @s dl_story matches 2 run " + tell("【任务】带着染血密函，前往诺丁城寻找守夜人·霍安（坐标约 -2085, 68, 253）。", "yellow"),
        "execute if score @s dl_story matches 2 run " + BUTTON_STATUS(),
    ]
    write("gameplay/storyline/step1_get_letter.mcfunction", L)

    # choice1_menu
    L = [
        tell("===== 霍安 · 密函抄本 =====", "gold", True),
        tell("霍安把密函凑近灯火，密密麻麻的暗鳞名单在桌上摊开。他抬头看你：", "white"),
        tell("“我连夜抄了一份副本。原本我留着，抄本你带出去——你打算把它交给谁？”", "gray"),
        tell("这个选择会永久生效，并影响后续 NPC 的态度、额外赠与和终章结局。", "dark_gray"),
        btn("[交给史莱克学院（门卫老周转交弗兰德）]", 204, "史莱克将记住你的选择", "green"),
        btn("[寄往武魂城档案库（收件人沈墨）]", 205, "武魂殿内也并非人人同流合污", "aqua"),
        btn("[留在自己手里，谁也不信]", 206, "只信自己的拳头和脑子", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/choice1_menu.mcfunction", L)

    # step2 霍安解读
    L = [
        "execute unless score @s dl_story matches 2 run " + tell("霍安：“现在不是说这些的时候。先办好你眼前的事。”", "gray"),
        cond_tell("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]", "霍安接过密函，借着一盏油灯逐行辨认真迹。他的脸色越来越沉。", "white"),
        cond_tell("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]", "“这是‘蚀魂计划’的名单——有人在暗中抽走平民魂师的魂力，再把罪名栽给野魂兽。落款是武魂殿的黑袍内务官，还有天斗城和星斗湖的联络点。”", "gray"),
        cond_tell("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]", "“名单牵连太大，单凭这封信扳不倒他们。先留着命，把该查的都查清。”", "gray"),
        cond_tell("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]", "【任务更新】霍安已解读密函：请在下方选择密函抄本的去向。", "yellow"),
        "execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tag @s add dl_story_letter_shown",
        "execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 if entity @s[tag=dl_story_letter_shown] run function douluo:gameplay/storyline/choice1_menu",
    ]
    write("gameplay/storyline/step2_decipher.mcfunction", L)

    # choice1_x
    branch1 = {
        1: ("史莱克的回信", "你把抄本卷进竹筒，交给了史莱克的门卫老周。老周沉着脸说：“弗兰德院长会记住这件事。史莱克，欠你一个人情。”",
            "【获得】金魂币 30、疗伤药 ×1", [("coin_gold", 30), ("heal_potion", 1)], "green"),
        2: ("寄往武魂城", "你托信得过的商队把抄本寄往武魂城档案库，收件人写着沈墨。也许武魂殿里，并非人人都是黑袍人的同谋。",
            "【获得】金魂币 30、魂力药剂 ×1", [("coin_gold", 30), ("power_potion", 1)], "aqua"),
        3: ("贴身收好", "你把抄本贴身收好。天底下能信的，只有自己的拳头和脑子。",
            "【获得】金魂币 15", [("coin_gold", 15)], "yellow"),
    }
    for n, (title, desc, reward, items, col) in branch1.items():
        L = [
            f"execute unless score @s dl_story matches 2 run " + tell("这个选择已经错过了时机。", "gray"),
            f"execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {js(comp('===== ' + title + ' =====', 'gold', True))}",
            f"execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {js(comp(desc, col))}",
            f"execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run tellraw @s {js(comp(reward, 'yellow'))}",
        ] + [f"execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run {g}" for g in give_lines(*items)] + [
            "execute if score @s dl_story matches 2 if score @s dl_story_choice1 matches 0 run scoreboard players set @s dl_story 3",
            f"execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches 0 run scoreboard players set @s dl_story_choice1 {n}",
            f"execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches {n} run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2",
            f"execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches {n} run title @s actionbar {{\"text\":\"第二章 · 星湖异动\",\"color\":\"gold\"}}",
            f"execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches {n} run " + tell("===== 第二章 · 星湖异动 =====", "gold", True),
            f"execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches {n} run tellraw @s " + js(comp("【任务】去星斗大森林旁的星斗小镇，找采药姑娘·阿萝（坐标约 714, 67, -56）。", "yellow")),
            f"execute if score @s dl_story matches 3 if score @s dl_story_choice1 matches {n} run " + BUTTON_STATUS(),
        ]
        write(f"gameplay/storyline/choice1_{n}.mcfunction", L)

    # step3 阿萝
    L = [
        "execute unless score @s dl_story matches 3 run " + tell("阿萝正低头分拣药草，似乎没有更多要说的了。", "gray"),
        cond_tell("if score @s dl_story matches 3", "===== 采药姑娘 · 阿萝 =====", "gold", True),
        cond_tell("if score @s dl_story matches 3", "阿萝抬起头，指尖还沾着草汁：“星斗湖最近的水不对劲。湖西岸半夜总有黑袍人进出，连魂兽都绕着走。”", "white"),
        cond_tell("if score @s dl_story matches 3", "“守林人石伯就住在湖边。他认得那些人的脚印，也知道营地藏在哪里。你去找他，提我的名字就行。”", "gray"),
        cond_tell("if score @s dl_story matches 3", "【获得】阿萝的草药包（进入星斗湖后口粮充足）", "yellow"),
        "execute if score @s dl_story matches 3 run scoreboard players set @s dl_story 4",
        "execute if score @s dl_story matches 4 run title @s actionbar {\"text\":\"前往星斗湖 · 寻找石伯\",\"color\":\"gold\"}",
        "execute if score @s dl_story matches 4 run " + tell("【任务】前往星斗湖，找守林人·石伯（坐标约 1966, 71, 424）。", "yellow"),
        "execute if score @s dl_story matches 4 run " + BUTTON_STATUS(),
    ]
    write("gameplay/storyline/step3_aruo.mcfunction", L)

    # step4 石伯（接委托/复命）
    L = [
        "execute unless score @s dl_story matches 4..6 run " + tell("石伯正望着湖面，没有新的事要交代。", "gray"),
        cond_tell("if score @s dl_story matches 4", "===== 星斗湖 · 石伯 =====", "gold", True),
        cond_tell("if score @s dl_story matches 4", "石伯用烟杆指了指湖西岸：“看见那片被踩秃的芦苇了吗？三个穿黑甲的蚀魂卫守着一口黑井，夜里往外运魂力结晶。”", "white"),
        cond_tell("if score @s dl_story matches 4", "“我老了，跑不动了。年轻人，替我把那三个家伙打发了，别让他们再糟蹋湖边。”", "gray"),
        "execute if score @s dl_story matches 4 run scoreboard players set @s dl_story 5",
        cond_tell("if score @s dl_story matches 5", "===== 湖畔蚀魂营地 =====", "gold", True),
        cond_tell("if score @s dl_story matches 5", "【任务】清剿湖畔营地的 3 名蚀魂卫。离开对话后点击下方按钮开战。", "yellow"),
        cond_btn("if score @s dl_story matches 5", "[清剿湖畔蚀魂营地（3 名蚀魂卫）]", 209, "在星斗湖畔召集战斗", "red"),
        cond_tell("if score @s dl_story matches 6", "===== 星斗湖 · 复命 =====", "gold", True),
        cond_tell("if score @s dl_story matches 6", "石伯看了看你衣角的焦痕，难得露出一丝笑：“干得漂亮。那口黑井我已经封了，里面有半张没烧完的转运单——下一站，天斗城。”", "white"),
        cond_tell("if score @s dl_story matches 6", "石伯：“天斗禁卫统领秦岳正在暗中查这件事。拿着这块木牌去见他，他会信的。”", "gray"),
        "execute if score @s dl_story matches 6 run " + give_lines(("coin_gold", 25), ("ring_crystal", 1))[0],
        "execute if score @s dl_story matches 6 run " + give_lines(("coin_gold", 25), ("ring_crystal", 1))[1],
        "execute if score @s dl_story matches 6 run " + tell("【获得】金魂币 25、魂环结晶 ×1", "yellow"),
        "execute if score @s dl_story matches 6 run scoreboard players set @s dl_story 7",
        "execute if score @s dl_story matches 7 run title @s actionbar {\"text\":\"第三章 · 天斗暗潮\",\"color\":\"gold\"}",
        "execute if score @s dl_story matches 7 run " + tell("===== 第三章 · 天斗暗潮 =====", "gold", True),
        "execute if score @s dl_story matches 7 run " + tell("【任务】前往天斗城，找禁卫统领·秦岳（坐标约 1353, 72, -1680）。", "yellow"),
        "execute if score @s dl_story matches 7 run " + BUTTON_STATUS(),
    ]
    write("gameplay/storyline/step4_shibo.mcfunction", L)

    # start_camp_fight
    L = [
        "execute unless score @s dl_story matches 5 run " + tell("现在没有需要清剿的营地。", "gray"),
        cond_tell("if score @s dl_story matches 5 if entity @s[tag=dl_story_clear_tag]", "【营地战】先击败附近的蚀魂卫。", "yellow"),
        cond_tell("if score @s dl_story matches 5 if entity @s[tag=!dl_story_clear_tag] if entity @e[type=!minecraft:player,tag=dl_story_foe,distance=..120]", "湖畔营地已经有人正在交战，先帮他们解决眼前的蚀魂卫。", "yellow"),
        "execute if score @s dl_story matches 5 if entity @s[tag=!dl_story_clear_tag] unless entity @e[type=!minecraft:player,tag=dl_story_foe,distance=..120] run function douluo:gameplay/storyline/spawn_foes",
    ]
    write("gameplay/storyline/start_camp_fight.mcfunction", L)

    foe_summon = [
        'execute at @s positioned ~3 ~ ~ run summon minecraft:husk ~ ~ ~ {Tags:["dl_story_foe","dl_v35"],CustomName:\'{"text":"蚀魂卫","color":"red","bold":true}\',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:60.0d},{Name:"minecraft:generic.attack_damage",Base:8.0d},{Name:"minecraft:generic.movement_speed",Base:0.26d},{Name:"minecraft:generic.follow_range",Base:32.0d}],Health:60.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}',
        'execute at @s positioned ~-3 ~ ~ run summon minecraft:husk ~ ~ ~ {Tags:["dl_story_foe","dl_v35"],CustomName:\'{"text":"蚀魂卫","color":"red","bold":true}\',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:60.0d},{Name:"minecraft:generic.attack_damage",Base:8.0d},{Name:"minecraft:generic.movement_speed",Base:0.26d},{Name:"minecraft:generic.follow_range",Base:32.0d}],Health:60.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}',
        'execute at @s positioned ~ ~ ~3 run summon minecraft:husk ~ ~ ~ {Tags:["dl_story_foe","dl_v35"],CustomName:\'{"text":"蚀魂卫","color":"red","bold":true}\',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:60.0d},{Name:"minecraft:generic.attack_damage",Base:8.0d},{Name:"minecraft:generic.movement_speed",Base:0.26d},{Name:"minecraft:generic.follow_range",Base:32.0d}],Health:60.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}',
        "tag @s add dl_story_clear_tag",
        "playsound minecraft:entity.husk.ambient master @s ~ ~ ~ 1 0.9",
        "title @s title {\"text\":\"蚀魂营地\",\"color\":\"red\",\"bold\":true}",
        "title @s subtitle {\"text\":\"击败 3 名蚀魂卫\",\"color\":\"yellow\"}",
    ]
    write("gameplay/storyline/spawn_foes.mcfunction", foe_summon)

    camp_done = [
        "execute unless score @s dl_story matches 5 run tag @s remove dl_story_clear_tag",
        "execute if score @s dl_story matches 5 run tag @s remove dl_story_clear_tag",
        "execute if score @s dl_story matches 5 run scoreboard players set @s dl_story 6",
        "execute if score @s dl_story matches 6 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.1",
        "execute if score @s dl_story matches 6 run title @s actionbar {\"text\":\"蚀魂营地已清剿 · 回石伯处复命\",\"color\":\"gold\"}",
        "execute if score @s dl_story matches 6 run " + tell("蚀魂营地已清剿。回星斗湖向守林人·石伯复命。", "yellow"),
        "execute if score @s dl_story matches 6 run " + give_lines(("coin_gold", 20), ("ring_crystal", 1))[0],
        "execute if score @s dl_story matches 6 run " + give_lines(("coin_gold", 20), ("ring_crystal", 1))[1],
        "execute if score @s dl_story matches 6 run " + BUTTON_STATUS(),
    ]
    write("gameplay/storyline/camp_done.mcfunction", camp_done)

    # step7 秦岳
    L = [
        "execute unless score @s dl_story matches 7 run " + tell("秦岳按着刀柄，目光扫过城门口，没有多说什么。", "gray"),
        cond_tell("if score @s dl_story matches 7", "===== 天斗禁卫统领 · 秦岳 =====", "gold", True),
        cond_tell("if score @s dl_story matches 7", "秦岳接过石伯的木牌，又听你说完星斗湖的黑井，眼神冷了下来。", "white"),
        cond_tell("if score @s dl_story matches 7", "“我查到一批来路不明的药草，都进了七宝琉璃宗的药庐。药庐的侍女青禾是我安插的眼线，她会告诉你那批货究竟藏着什么。”", "gray"),
        cond_tell("if score @s dl_story matches 7", "“天斗皇室不便直接插手宗门事务，你以自由魂师的身份去，反而更稳妥。”", "gray"),
        "execute if score @s dl_story matches 7 run scoreboard players set @s dl_story 8",
        "execute if score @s dl_story matches 8 run title @s actionbar {\"text\":\"前往七宝药庐 · 寻找青禾\",\"color\":\"gold\"}",
        "execute if score @s dl_story matches 8 run " + tell("【任务】前往七宝琉璃宗药庐，找侍女·青禾（坐标约 598, 84, -1693）。", "yellow"),
        "execute if score @s dl_story matches 8 run " + BUTTON_STATUS(),
    ]
    write("gameplay/storyline/step7_qinyue.mcfunction", L)

    # step8 青禾
    L = [
        "execute unless score @s dl_story matches 8 run " + tell("青禾正低头整理药柜，似乎不便再多言。", "gray"),
        cond_tell("if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard]", "===== 七宝药庐 · 青禾 =====", "gold", True),
        cond_tell("if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard]", "青禾把一包药粉推到你面前，压低声音：“最近药庐失窃了三瓶‘凝魂露’，账册上却写着‘损耗’。我偷偷留了失窃记录和一瓶残液。”", "white"),
        cond_tell("if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard]", "“凝魂露能暂时剥离平民魂师的武魂。有人想用七宝琉璃宗的名义，把这件事嫁祸给宗门。”", "gray"),
        cond_tell("if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard]", "【任务更新】请选择药庐失窃证据的去向。", "yellow"),
        "execute if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard] run tag @s add dl_story_qinghe_heard",
        "execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 if entity @s[tag=dl_story_qinghe_heard] run function douluo:gameplay/storyline/choice2_menu",
    ]
    write("gameplay/storyline/step8_qinghe.mcfunction", L)

    L = [
        tell("===== 青禾 · 失窃证据 =====", "gold", True),
        tell("青禾把失窃记录和凝魂露残液摆在你面前：“这两样东西交给谁，都可能引来杀身之祸。”", "white"),
        tell("这个选择会永久生效，并影响后续 NPC 的态度、额外赠与和终章结局。", "dark_gray"),
        btn("[交给天斗皇室（秦岳）]", 212, "皇室会公开追查，但也会把你推上台面", "green"),
        btn("[交给七宝琉璃宗自查]", 213, "宗门会欠你一份人情", "aqua"),
        btn("[烧掉证据，只记在心里]", 214, "不打草惊蛇，独自查下去", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/choice2_menu.mcfunction", L)

    choice2 = {
        1: ("求证天斗皇室", "你把失窃记录和凝魂露残液交给秦岳。秦岳点头：“有这些，皇室就能名正言顺地查武魂殿的内务官。”",
            "【获得】金魂币 25", [("coin_gold", 25)], "green"),
        2: ("七宝琉璃宗自查", "你把证据交还七宝琉璃宗。宁宗主沉默许久，派人送来一枚谢礼，也将失窃记录另抄了一份给武魂城。",
            "【获得】疗伤药 ×1", [("heal_potion", 1)], "aqua"),
        3: ("证据焚毁", "你把失窃记录和残液一并烧了。青禾看着火光，轻声说：“这样他们就不会提防你了。”",
            "【获得】金魂币 15", [("coin_gold", 15)], "yellow"),
    }
    for n, (t, desc, rw, items, col) in choice2.items():
        L = [
            f"execute unless score @s dl_story matches 8 run " + tell("这个选择已经错过了时机。", "gray"),
            f"execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {js(comp('===== ' + t + ' =====', 'gold', True))}",
            f"execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {js(comp(desc, col))}",
            f"execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run tellraw @s {js(comp(rw, 'yellow'))}",
        ] + [f"execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run {g}" for g in give_lines(*items)] + [
            "execute if score @s dl_story matches 8 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story 9",
            f"execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches 0 run scoreboard players set @s dl_story_choice2 {n}",
            f"execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches {n} run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2",
            f"execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches {n} run title @s actionbar {{\"text\":\"第四章 · 教皇殿的阴影\",\"color\":\"gold\"}}",
            f"execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches {n} run " + tell("===== 第四章 · 教皇殿的阴影 =====", "gold", True),
            f"execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches {n} run " + tell("【任务】前往武魂城，找档案官·沈墨（坐标约 3572, 72, 1046）。", "yellow"),
            f"execute if score @s dl_story matches 9 if score @s dl_story_choice2 matches {n} run " + BUTTON_STATUS(),
        ]
        write(f"gameplay/storyline/choice2_{n}.mcfunction", L)

    # step9 沈墨
    L = [
        "execute unless score @s dl_story matches 9 run " + tell("沈墨推了推眼镜，继续整理卷宗。", "gray"),
        cond_tell("if score @s dl_story matches 9", "===== 武魂城档案官 · 沈墨 =====", "gold", True),
        cond_tell("if score @s dl_story matches 9", "沈墨把一卷封存档案抽出来，声音低得几乎听不见：“蚀魂计划确实在教皇殿内务府名下，卷宗编号和霍安解出的暗号完全对得上。”", "white"),
        cond_tell("if score @s dl_story matches 9", "“但这份卷宗只有教皇殿里的人能调阅。扫地老仆陈伯在殿里待了四十年，他什么都知道。你去找他，别惊动比比东。”", "gray"),
        "execute if score @s dl_story matches 9 run scoreboard players set @s dl_story 10",
        "execute if score @s dl_story matches 10 run title @s actionbar {\"text\":\"前往教皇殿 · 寻找陈伯\",\"color\":\"gold\"}",
        "execute if score @s dl_story matches 10 run " + tell("【任务】前往武魂城教皇殿，找扫地老仆·陈伯（坐标约 3589, 101, 896）。", "yellow"),
        "execute if score @s dl_story matches 10 run " + BUTTON_STATUS(),
    ]
    write("gameplay/storyline/step9_shenmo.mcfunction", L)

    # step10 陈伯
    L = [
        tell("===== 教皇殿 · 陈伯 =====", "gold", True),
        tell("陈伯放下扫帚，抬头看向教皇殿高处的阴影，像是早就料到你会来。", "white"),
        tell("“三年前，教皇殿内务府暗中启动蚀魂计划：以七宝药庐的凝魂露为引，抽取平民魂师的先天魂力，再卖给武魂殿高层续接魂环。名单本是用来清除知情者的。”", "gray"),
        tell("“如今，那颗杂糅了无数魂力的‘腥红魂核’已经成了气候。它的化身‘夜溟’藏在杀戮之都黑市深处。”", "gray"),
        tell("“我一个扫地的，能给你的只有这些真相。接下来怎么走，得你自己选。”", "white"),
        "tag @s add dl_story_chenbo_heard",
        "scoreboard players set @s dl_story 11",
        "title @s actionbar {\"text\":\"真相已明 · 选择你的道路\",\"color\":\"gold\"}",
        "execute if score @s dl_story_path matches 0 run function douluo:gameplay/storyline/choice_path_menu",
        "execute unless score @s dl_story_path matches 0 run " + BUTTON_STATUS(),
    ]
    # 若已经听过真相、不是第一次点，不再重复长段；放到 talk_servant 里判断 tag
    write("gameplay/storyline/step10_chenbo.mcfunction", L)

    # 陈伯的首次揭示专用（仅在未听时调用）
    L_first = [
        tell("===== 教皇殿 · 陈伯 =====", "gold", True),
        tell("陈伯放下扫帚，抬头看向教皇殿高处的阴影，像是早就料到你会来。", "white"),
        tell("“三年前，教皇殿内务府暗中启动蚀魂计划：以七宝药庐的凝魂露为引，抽取平民魂师的先天魂力，再卖给武魂殿高层续接魂环。名单本是用来清除知情者的。”", "gray"),
        tell("“如今，那颗杂糅了无数魂力的‘腥红魂核’已经成了气候。它的化身‘夜溟’藏在杀戮之都黑市深处。”", "gray"),
        tell("“我一个扫地的，能给你的只有这些真相。接下来怎么走，得你自己选。”", "white"),
        "tag @s add dl_story_chenbo_heard",
        "scoreboard players set @s dl_story 11",
        "title @s actionbar {\"text\":\"真相已明 · 选择你的道路\",\"color\":\"gold\"}",
        "function douluo:gameplay/storyline/choice_path_menu",
    ]
    write("gameplay/storyline/reveal_chenbo.mcfunction", L_first)

    L = [
        tell("===== 陈伯 · 你的道路 =====", "gold", True),
        tell("陈伯把选择摆在你面前。这个选择会永久生效，并决定终章 Boss 战的协助者与可触发的结局。", "white"),
        btn("[与史莱克并肩：把真相带出武魂城，联合史莱克与唐门]", 217, "道路①：史莱克并肩（可触结局①破晓之盟）", "green"),
        btn("[留作武魂殿内应：从内部扳倒黑袍内务府]", 218, "道路②：武魂殿内应（可触结局②武魂新序）", "aqua"),
        btn("[借杀戮之都之手：以血还血，深入黑市]", 219, "道路③：借杀戮之都（可触结局④自由之魂）", "red"),
        btn("[独行：谁也不依靠，自己终结这一切]", 220, "道路④：独行（可触结局④自由之魂）", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/choice_path_menu.mcfunction", L)

    paths = {
        1: ("史莱克并肩", "你决定把真相带去史莱克。陈伯递给你一枚不起眼的铜扣：“老周认得它。”", "green", [("coin_gold", 20), ("heal_potion", 1)]),
        2: ("武魂殿内应", "你决定留在武魂殿内部。陈伯把一枚内务府腰牌塞给你：“从今日起，你是沈墨保下的人。”", "aqua", [("coin_gold", 20), ("power_potion", 1)]),
        3: ("借杀戮之都", "你决定借杀戮之都的手清算蚀魂殿。陈伯低声说：“影七欠我一条命，你提陈伯，他会帮你。”", "red", [("coin_gold", 20), ("ring_crystal", 1)]),
        4: ("独行", "你决定独自走完这条路。陈伯看了你很久，最后只是把扫帚靠回墙边：“去吧，孩子。”", "yellow", [("coin_gold", 20), ("heal_potion", 1)]),
    }
    for n, (name, desc, col, items) in paths.items():
        L = [
            "execute unless score @s dl_story matches 11 run " + tell("道路已经选定，无法更改。", "gray"),
            "execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run tellraw @s " + js(comp("===== 道路 · " + name + " =====", "gold", True)),
            "execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run tellraw @s " + js(comp(desc, col)),
            f"execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run scoreboard players set @s dl_story_path {n}",
            "execute if score @s dl_story matches 11 if score @s dl_story_path matches " + str(n) + " run scoreboard players set @s dl_story 12",
        ] + [f"execute if score @s dl_story matches 12 if score @s dl_story_path matches {n} run {g}" for g in give_lines(*items)] + [
            f"execute if score @s dl_story matches 12 if score @s dl_story_path matches {n} run title @s actionbar {{\"text\":\"终章 · 腥红之核\",\"color\":\"red\"}}",
            f"execute if score @s dl_story matches 12 if score @s dl_story_path matches {n} run " + tell("===== 终章 · 腥红之核 =====", "gold", True),
            f"execute if score @s dl_story matches 12 if score @s dl_story_path matches {n} run " + tell("【任务】前往杀戮之都黑市，找密探·影七（坐标约 -244, 40, 257）。", "yellow"),
            f"execute if score @s dl_story matches 12 if score @s dl_story_path matches {n} run " + BUTTON_STATUS(),
        ]
        write(f"gameplay/storyline/path_{n}.mcfunction", L)


def build_final_and_endings():
    # 开终章 Boss
    boss_nbt = (
        '{Tags:["dl_story_boss","dl_v35"],CustomName:\'{"text":"蚀魂化身·夜溟","color":"dark_red","bold":true}\','
        'CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,'
        'Attributes:[{Name:"minecraft:generic.max_health",Base:500.0d},{Name:"minecraft:generic.attack_damage",Base:18.0d},'
        '{Name:"minecraft:generic.movement_speed",Base:0.3d},{Name:"minecraft:generic.knockback_resistance",Base:0.6d},'
        '{Name:"minecraft:generic.follow_range",Base:40.0d}],'
        'Health:500.0f,HandItems:[{id:"minecraft:netherite_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],'
        'ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",'
        'ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}],'
        'Passengers:[{id:"minecraft:item_display",Tags:["dl_story_boss_model","dl_v35"],'
        'item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7042}},'
        'transformation:{translation:[0f,-0.6125f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.5f,1.5f,1.5f]},'
        'view_range:48.0f}]}'
    )
    L = [
        "execute unless score @s dl_story matches 12 run " + tell("现在还没有到与夜溟决战的时刻。", "gray"),
        "execute if score @s dl_story matches 12 if entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..120] run " + tell("蚀魂化身已经出现在黑市深处，先解决它。", "yellow"),
        "execute if score @s dl_story matches 12 unless entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..120] run function douluo:gameplay/storyline/spawn_final_boss",
    ]
    write("gameplay/storyline/start_final_boss.mcfunction", L)

    L = [
        "tag @s add dl_story_boss_fight",
        "scoreboard players set @s dl_story 13",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]",
        "execute at @s positioned ^ ^ ^5 run summon minecraft:husk ~ ~ ~ " + boss_nbt,
        "playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.8 0.7",
        "title @s title {\"text\":\"蚀魂化身·夜溟\",\"color\":\"dark_red\",\"bold\":true}",
        "title @s subtitle {\"text\":\"击败它，终结蚀魂计划\",\"color\":\"red\"}",
        tell("===== 终章 · 腥红之核 =====", "gold", True),
        tell("黑市深处的血雾骤然翻涌，蚀魂化身·夜溟（500 点生命）挡在你面前。", "white"),
        tell("【任务】击败蚀魂化身·夜溟。", "red"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/spawn_final_boss.mcfunction", L)

    L = [
        "tag @s remove dl_story_boss_fight",
        "scoreboard players set @s dl_story 14",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]",
        item_give("coin_gold", 50), item_give("ring_crystal", 2),
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8",
        "title @s title {\"text\":\"蚀魂化身已败\",\"color\":\"gold\",\"bold\":true}",
        "title @s subtitle {\"text\":\"与影七对话，决定魂核的最终归属\",\"color\":\"yellow\"}",
        tell("===== 终章 · 腥红魂核 =====", "gold", True),
        tell("夜溟的身形在血雾中崩散，只留下一枚仍在搏动的腥红魂核。", "white"),
        tell("影七从暗处走出，目光落在魂核上：“这东西怎么处置，由你决定。但记住——每一个选择都会留下代价。”", "gray"),
        tell("【获得】金魂币 50、魂环结晶 ×2", "yellow"),
        "function douluo:gameplay/storyline/final_menu",
    ]
    write("gameplay/storyline/final_win.mcfunction", L)

    L = [
        tell("===== 影七 · 魂核的归属 =====", "gold", True),
        tell("腥红魂核悬浮在你与影七之间，映得整条黑市巷道一片暗红。", "white"),
        btn("[摧毁魂核——让蚀魂计划彻底终结]", 223, "最终选择①：摧毁（结局取决于你此前选择的道路）", "green"),
        btn("[吸收魂核——把力量握在自己手中]", 224, "最终选择②：吸收（进入结局③修罗新王）", "red"),
        btn("[封印魂核——把它交给海神岛的海灯镇压]", 225, "最终选择③：封印（进入结局④自由之魂）", "aqua"),
        tell("最终选择不可更改，请慎重。", "dark_gray"),
    ]
    write("gameplay/storyline/final_menu.mcfunction", L)

    for n, title in [(1, "摧毁魂核"), (2, "吸收魂核"), (3, "封印魂核")]:
        L = [
            f"execute unless score @s dl_story matches 14 run " + tell("现在还不是决定魂核归属的时候。", "gray"),
            f"execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run tellraw @s {js(comp('===== ' + title + ' =====', 'gold', True))}",
            "execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run scoreboard players set @s dl_story_final " + str(n),
            "execute if score @s dl_story matches 14 if score @s dl_story_final matches " + str(n) + " run function douluo:gameplay/storyline/ending_resolve",
        ]
        write(f"gameplay/storyline/final_{n}.mcfunction", L)

    L = [
        "execute if score @s dl_story_final matches 2 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_3",
        "execute if score @s dl_story_final matches 1 if score @s dl_story_path matches 1 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_1",
        "execute if score @s dl_story_final matches 1 if score @s dl_story_path matches 2 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_2",
        # 摧毁魂核时：道路 3（借杀戮之都）、4（独行）以及尚未选路（如作弊跳关 path=0）均按结局④自由之魂结算
        "execute if score @s dl_story_final matches 1 unless score @s dl_story_path matches 1..2 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_4",
        "execute if score @s dl_story_final matches 3 unless score @s dl_story_end matches 1.. run function douluo:gameplay/storyline/ending_4",
    ]
    write("gameplay/storyline/ending_resolve.mcfunction", L)

    endings = {
        1: ("破晓之盟", [
            "你击碎了腥红魂核。星光从裂缝中倾泻而出，夜溟的嘶吼在黎明里消散。",
            "史莱克与唐门将蚀魂计划公之于众，大陆上被夺走的魂力，终于回到了原本的主人身边。",
            "老杰克说，圣魂村今年的麦子长得格外好。",
        ], [("coin_gold", 300), ("ring_crystal", 5), ("bone_shard", 3), ("fairy_herb", 1)], "green"),
        2: ("武魂新序", [
            "你击碎了腥红魂核，也击碎了武魂殿高墙里的旧秩序。沈墨把档案公之于众，陈伯亲眼看着黑袍内务官被逐出教皇殿。",
            "新的武魂殿不再以血脉论高低，平民魂师第一次走进了议事厅。",
            "有人说这是背叛，有人说这是新生。你只是把剑收了回去。",
        ], [("coin_gold", 400), ("ring_crystal", 6), ("bone_shard", 2), ("power_potion", 2)], "aqua"),
        3: ("修罗新王", [
            "你握住了腥红魂核。滚烫的力量顺着经脉涌入，杀戮之都的血雾在你脚下臣服。",
            "影七单膝跪地，称你为新的修罗之王。夜溟残余的意志，成了你王座下第一缕回声。",
            "力量没有善恶，但握着它的人，从此再也不能回头。",
        ], [("coin_gold", 500), ("ring_crystal", 8), ("bone_shard", 4), ("power_potion", 2)], "dark_red"),
        4: ("自由之魂", [
            "你没有把魂核交给任何势力。腥红魂核被海神岛的海灯封印，或被你亲手沉入无人知晓的深海。",
            "史莱克、武魂殿、杀戮之都都在找你，可你早已背着行囊，走在下一段旅途上。",
            "自由魂师不问归处——天大地大，哪里都能是新的起点。",
        ], [("coin_gold", 350), ("ring_crystal", 5), ("fairy_herb", 2), ("heal_potion", 2)], "yellow"),
    }
    for n, (name, story, items, col) in endings.items():
        L = [
            f"execute unless score @s dl_story matches 14 run " + tell("现在还不是结局结算的时候。", "gray"),
            f"execute if score @s dl_story matches 14 run tellraw @s {js(comp('===== 结局 · ' + name + ' =====', 'gold', True))}",
            f"execute if score @s dl_story matches 14 run scoreboard players set @s dl_story_end {n}",
            "execute if score @s dl_story matches 14 run scoreboard players set @s dl_story 15",
            "execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_done] run tag @s add dl_story_done",
            f"execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_end_{n}] run tag @s add dl_story_end_{n}",
        ] + [f"execute if score @s dl_story matches 15 run tellraw @s {js(comp(x, col))}" for x in story] + [
            f"execute if score @s dl_story matches 15 run {g}" for g in give_lines(*items)
        ] + [
            "execute if score @s dl_story matches 15 run tellraw @s " + js(comp(
                "【结局奖励】" + "、".join(f"{dl_data.COMMON_ITEMS[k][2]}×{v}" for k, v in items), "yellow")),
            "execute if score @s dl_story matches 15 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.7",
            "execute if score @s dl_story matches 15 run title @s title " + js(comp("结局 · " + name, "gold", True)),
            "execute if score @s dl_story matches 15 run title @s subtitle " + js(comp("《蚀魂暗线》完结", "gray", False)),
            "execute if score @s dl_story matches 15 run " + BUTTON_STATUS(),
        ]
        write(f"gameplay/storyline/ending_{n}.mcfunction", L)


def build_tavern_and_gifts():
    bloody_nbt = (
        'minecraft:potion{Potion:"minecraft:water",display:{Name:\'{"text":"血腥玛丽","color":"dark_red","bold":true,"italic":false}\','
        'Lore:[\'{"text":"在杀戮之都小镇的血腥玛丽酒馆内饮下","color":"gray","italic":false}\','
        '\'{"text":"便会被拉入杀戮之都的维度","color":"dark_gray","italic":false}\']},'
        'CustomPotionColor:7274520,CustomPotionEffects:[{Id:24b,Amplifier:0b,Duration:80,ShowParticles:0b}]}'
    )
    L = [
        "scoreboard players set #v35_cnt dl_tmp 0",
        "execute store result score #v35_cnt dl_tmp run clear @s minecraft:snowball{CustomModelData:2201} 0",
        "execute if score #v35_cnt dl_tmp matches 1.. run clear @s minecraft:snowball{CustomModelData:2201} 1",
        "execute if score #v35_cnt dl_tmp matches 1.. run scoreboard players remove #v35_cnt dl_tmp 1",
        f"execute if score #v35_cnt dl_tmp matches 0.. run give @s {bloody_nbt} 1",
        "execute if score #v35_cnt dl_tmp matches 0.. run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2",
        tell("===== 血腥玛丽酒馆 =====", "dark_red", True),
        cond_tell("if score #v35_cnt dl_tmp matches 0..", "血玛丽把一杯暗红的酒推到你面前：“一杯血腥玛丽，收你 1 枚金魂币。”", "white"),
        cond_tell("if score #v35_cnt dl_tmp matches 0..", "【获得】血腥玛丽 ×1（在酒馆内饮下即可进入杀戮之都）", "yellow"),
        cond_tell("if score #v35_cnt dl_tmp matches 0..", "兑换后剩余金魂币：", "gray"),
        "execute if score #v35_cnt dl_tmp matches 0.. run tellraw @s [{\"text\":\"  \",\"italic\":false},{\"score\":{\"name\":\"#v35_cnt\",\"objective\":\"dl_tmp\"},\"color\":\"gold\"},{\"text\":\" 枚（背包内全部金魂币）\",\"italic\":false,\"color\":\"gray\"}]",
        "execute unless score #v35_cnt dl_tmp matches 0.. run " + tell("你身上的金魂币不够。血腥玛丽 1 枚金魂币一杯。", "red"),
        "execute unless score #v35_cnt dl_tmp matches 0.. run " + tell("（金魂币是大陆流通货币，可通过悬赏、商队与剧情奖励获得。）", "gray"),
        BUTTON_STATUS(),
    ]
    # 注：上面的 0.. 判定在未兑换时也会为真；改用 #v35_cnt 的交换前数值做显式分支
    L = [
        "scoreboard players set #v35_cnt dl_tmp 0",
        "execute store result score #v35_cnt dl_tmp run clear @s minecraft:snowball{CustomModelData:2201} 0",
        "execute if score #v35_cnt dl_tmp matches ..0 run scoreboard players set #v35_cnt dl_tmp 0",
        "execute if score #v35_cnt dl_tmp matches 1.. run clear @s minecraft:snowball{CustomModelData:2201} 1",
        "execute if score #v35_cnt dl_tmp matches 1.. run scoreboard players remove #v35_cnt dl_tmp 1",
        f"execute if score #v35_cnt dl_tmp matches 0.. run give @s {bloody_nbt} 1",
        "execute if score #v35_cnt dl_tmp matches 1 run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2",
        tell("===== 血腥玛丽酒馆 =====", "dark_red", True),
        cond_tell("if score #v35_cnt dl_tmp matches 0..", "血玛丽把一杯暗红的酒推到你面前：“一杯血腥玛丽，收你 1 枚金魂币。”", "white"),
        cond_tell("if score #v35_cnt dl_tmp matches 0..", "【获得】血腥玛丽 ×1（在酒馆内饮下即可进入杀戮之都）", "yellow"),
        "execute if score #v35_cnt dl_tmp matches 0.. run tellraw @s [{\"text\":\"兑换后剩余金魂币：\",\"italic\":false,\"color\":\"gray\"},{\"score\":{\"name\":\"#v35_cnt\",\"objective\":\"dl_tmp\"},\"color\":\"gold\"},{\"text\":\" 枚（背包内全部金魂币）\",\"italic\":false,\"color\":\"gray\"}]",
        BUTTON_STATUS(),
    ]
    # 关键：必须在兑换之前记录“是否有至少 1 枚”，否则 0 枚时会误发酒；用 #v35_has 记录
    L = [
        "scoreboard players set #v35_cnt dl_tmp 0",
        "execute store result score #v35_cnt dl_tmp run clear @s minecraft:snowball{CustomModelData:2201} 0",
        "scoreboard players set #v35_has dl_tmp 0",
        "execute if score #v35_cnt dl_tmp matches 1.. run scoreboard players set #v35_has dl_tmp 1",
        "execute if score #v35_cnt dl_tmp matches 1.. run clear @s minecraft:snowball{CustomModelData:2201} 1",
        "execute if score #v35_cnt dl_tmp matches 1.. run scoreboard players remove #v35_cnt dl_tmp 1",
        f"execute if score #v35_has dl_tmp matches 1 run give @s {bloody_nbt} 1",
        "execute if score #v35_has dl_tmp matches 1 run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2",
        tell("===== 血腥玛丽酒馆 =====", "dark_red", True),
        cond_tell("if score #v35_has dl_tmp matches 1", "血玛丽把一杯暗红的酒推到你面前：“一杯血腥玛丽，收你 1 枚金魂币。”", "white"),
        cond_tell("if score #v35_has dl_tmp matches 1", "【获得】血腥玛丽 ×1（在酒馆内饮下即可进入杀戮之都）", "yellow"),
        "execute if score #v35_has dl_tmp matches 1 run tellraw @s [{\"text\":\"兑换后剩余金魂币：\",\"italic\":false,\"color\":\"gray\"},{\"score\":{\"name\":\"#v35_cnt\",\"objective\":\"dl_tmp\"},\"color\":\"gold\"},{\"text\":\" 枚（背包内全部金魂币）\",\"italic\":false,\"color\":\"gray\"}]",
        cond_tell("if score #v35_has dl_tmp matches 0", "你身上的金魂币不够。血腥玛丽 1 枚金魂币一杯。", "red"),
        cond_tell("if score #v35_has dl_tmp matches 0", "（金魂币是大陆流通货币，可通过悬赏、商队与剧情奖励获得。）", "gray"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/tavern_buy.mcfunction", L)

    def gift_fn(fn, who, line, req_parts, fail_lines, tag, items, col):
        cond_all = " ".join(req_parts)
        cond_gift = f"{cond_all} unless entity @s[tag={tag}]"
        L = list(fail_lines)
        L.append(f"execute {cond_all} if entity @s[tag={tag}] run " + tell("这份礼物已经领取过了。", "gray"))
        L += [
            f"execute {cond_gift} run tellraw @s {js(comp('===== ' + who + ' =====', 'gold', True))}",
            f"execute {cond_gift} run tellraw @s {js(comp(line, col))}",
            f"execute {cond_gift} run tellraw @s {js(comp('【获得】' + '、'.join(f'{dl_data.COMMON_ITEMS[k][2]}×{v}' for k, v in items), 'yellow'))}",
        ]
        L += [f"execute {cond_gift} run {g}" for g in give_lines(*items)]
        L += [
            f"execute {cond_gift} run tag @s add {tag}",
            f"execute {cond_gift} run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 1.2",
            BUTTON_STATUS(),
        ]
        write(f"gameplay/storyline/{fn}.mcfunction", L)

    gift_fn("gift_shrek", "史莱克门卫·老周",
            "老周从门房里摸出一袋金魂币塞给你：“院长吩咐的，别声张。”",
            ["if score @s dl_story_choice1 matches 1", "if score @s dl_story matches 3.."],
            ["execute unless score @s dl_story_choice1 matches 1 run " + tell("老周摆摆手：“史莱克不收无名之礼。你先把该交的东西交到该交的人手里。”", "gray"),
             "execute if score @s dl_story_choice1 matches 1 unless score @s dl_story matches 3.. run " + tell("老周：“你先把眼前的事办完，再谈谢礼。”", "gray")],
            "dl_gift_story_shrek", [("coin_gold", 30), ("heal_potion", 2)], "green")

    gift_fn("gift_wuhun", "武魂城档案官·沈墨",
            "沈墨把一小瓶魂力药剂推过桌角：“档案库的谢礼，拿好。”",
            ["if score @s dl_story_choice1 matches 2", "if score @s dl_story matches 9.."],
            ["execute unless score @s dl_story_choice1 matches 2 run " + tell("沈墨头也不抬：“档案库的谢礼，只给把抄本寄回来的人。”", "gray"),
             "execute if score @s dl_story_choice1 matches 2 unless score @s dl_story matches 9.. run " + tell("沈墨：“等你查到武魂城这一层，再来找我。”", "gray")],
            "dl_gift_story_wuhun", [("coin_gold", 30), ("power_potion", 1)], "aqua")

    gift_fn("gift_ice", "极北雪原斥候·白霜",
            "白霜把一包冻得硬邦邦的雪原补给丢给你：“北边冷，别空着肚子赶路。”",
            ["if score @s dl_story matches 7.."],
            ["execute unless score @s dl_story matches 7.. run " + tell("白霜：“等你查到第三章，我们才有合作的必要。”", "gray")],
            "dl_gift_story_ice", [("heal_potion", 2), ("power_potion", 1)], "white")

    # 海神岛祝福
    L = [
        "execute unless score @s dl_story matches 12.. run " + tell("海月轻轻摇头：“海灯还未到该亮的时候。”", "gray"),
        "execute if score @s dl_story matches 12.. unless score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run " + tell("海月看着海灯：“你身上没有海神岛要等的人的气息。”", "gray"),
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 if entity @s[tag=dl_gift_story_haishen] run " + tell("海月：“海灯已经为你亮过一次。带着它的祝福，走你的路吧。”", "gray"),
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s " + js(comp("===== 海神岛守灯巫女 · 海月 =====", "gold", True)),
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s " + js(comp("海月将一盏海灯举到你面前：“独行之人最容易被黑暗吞没。让这盏灯替你挡一次风浪吧。”", "aqua")),
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tellraw @s " + js(comp("【获得】海神岛的祝福（抗性提升 IV、伤害吸收 IV，持续 120 秒）", "yellow")),
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run effect give @s minecraft:resistance 120 3 true",
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run effect give @s minecraft:absorption 120 3 true",
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run tag @s add dl_gift_story_haishen",
        "execute if score @s dl_story matches 12.. if score @s dl_story_path matches 4 unless entity @s[tag=dl_gift_story_haishen] run playsound minecraft:block.conduit.activate master @s ~ ~ ~ 1 1",
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/gift_haishen.mcfunction", L)

# ============================================================
# 三、NPC 对话函数
# ============================================================
def build_talks():
    # ---- 血玛丽（含兑换入口）----
    L = [
        tell("===== 酒馆老板·血玛丽 =====", "gold", True),
        tell("“欢迎来到血腥玛丽酒馆。金魂币在这镇上，比命还硬。”", "white"),
        tell("【血腥玛丽】1 枚金魂币一杯；在酒馆内饮下即可进入杀戮之都。", "yellow"),
        btn("[用 1 枚金魂币换一杯血腥玛丽]", 226, "消耗 1 枚金魂币（雪球 CMD 2201）兑换 1 杯血腥玛丽", "gold"),
        cond_tell("if score @s dl_story matches 0", "血玛丽压低声音：“圣魂村最近来了个带血信的外乡人。你身上有魂师的味儿，去看看吧。”", "gray"),
        cond_btn("if score @s dl_story matches 0", "[听血玛丽讲血信的传闻（开启主线）]", 201, "开启主线《蚀魂暗线》第一章", "aqua"),
        cond_tell("if score @s dl_story matches 1..2", "“信往北边去了。圣魂村的阿七、诺丁城的守夜人霍安……这条路可不好走。”", "gray"),
        cond_tell("if score @s dl_story matches 3..6", "“星斗大森林湖边最近不太平，黑袍人把魂兽都惊跑了。阿萝那丫头应该知道点什么。”", "gray"),
        cond_tell("if score @s dl_story matches 7..10", "“天斗城和武魂城都在查同一件事。记住，血酒能暖身子，却暖不了人心。”", "gray"),
        cond_tell("if score @s dl_story matches 11", "“路是自己选的。选哪条都不容易——想好了，再来喝一杯。”", "gray"),
        cond_tell("if score @s dl_story matches 12..14", "“影七在黑市等你了。推开那扇暗门之前，把该问的都问清楚。”", "gray"),
        cond_tell("if score @s dl_story_end matches 1", "“破晓了……酒馆里很多年没见过这么亮的早晨。第一杯算我的。”", "green"),
        cond_tell("if score @s dl_story_end matches 2", "“武魂城换了新规矩，连我这儿的酒钱都涨了。不过你的那一杯，还是老价钱。”", "aqua"),
        cond_tell("if score @s dl_story_end matches 3", "“修罗之王？呵……坐吧，这杯酒不掺水。”", "dark_red"),
        cond_tell("if score @s dl_story_end matches 4", "“自由魂师？这年头，敢这么活着的人不多了。喝完这杯，想去哪就去哪。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_tavern_bloody.mcfunction", L)

    # ---- 老杰克 ----
    L = [
        tell("===== 圣魂村村长 · 老杰克 =====", "gold", True),
        tell("老杰克把风灯挂在门檐下：“孩子，外面风大，进屋喝口热水再走吧。”", "white"),
        cond_tell("if score @s dl_story matches 0", "“村口老树下那个叫阿七的年轻人伤得不轻，怀里死死抱着半封染血的信。他要找信得过的人。”", "gray"),
        cond_btn("if score @s dl_story matches 0", "[询问村口的外乡人（开启主线）]", 200, "开启主线《蚀魂暗线》第一章", "aqua"),
        cond_tell("if score @s dl_story matches 1", "“阿七就在村口老树下。快去吧，那封信拖不得。”", "gray"),
        cond_tell("if score @s dl_story matches 2..14", "“你带着的那封血信，是全村人用命换来的。别辜负它。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“无论你走了多远，圣魂村永远给你留着一盏灯。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_chief.mcfunction", L)

    # ---- 阿七 ----
    L = [
        tell("===== 信使 · 阿七 =====", "gold", True),
        cond_tell("if score @s dl_story matches 0", "阿七靠着树干喘着气：“咳……你是谁派来的？先去……找老杰克村长……”", "gray"),
        cond_tell("if score @s dl_story matches 1", "阿七把染血密函从怀里抽出来，递到你面前。", "white"),
        cond_tell("if score @s dl_story matches 1", "“名单上的人，都在诺丁、星斗、天斗和武魂城。去诺丁城找守夜人霍安……”", "gray"),
        cond_btn("if score @s dl_story matches 1", "[接过染血密函]", 202, "接过染血密函，进入第二章", "aqua"),
        cond_tell("if score @s dl_story matches 2..14", "“诺丁城的霍安认得信上的暗号。还有……小心武魂殿里那些穿白衣的人。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“路走完了？咳……看来我没把信交错人。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_courier.mcfunction", L)

    # ---- 霍安 ----
    L = [
        tell("===== 诺丁守夜人 · 霍安 =====", "gold", True),
        tell("霍安把灯笼调暗了些：“夜还长，说吧。”", "white"),
        cond_tell("if score @s dl_story matches 0..1", "“我这儿只有夜风和巡更的梆子声。有正事再来找我。”", "gray"),
        cond_tell("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]", "“你怀里那封信……拿出来我看看。”", "gray"),
        cond_btn("if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown]", "[把染血密函交给霍安解读]", 203, "解读染血密函上的暗号", "aqua"),
        cond_tell("if score @s dl_story matches 2 if entity @s[tag=dl_story_letter_shown] if score @s dl_story_choice1 matches 0", "“抄本在你手里。想好了交给谁，就点下面的选择。”", "gray"),
        "execute if score @s dl_story matches 2 if entity @s[tag=dl_story_letter_shown] if score @s dl_story_choice1 matches 0 run function douluo:gameplay/storyline/choice1_menu",
        cond_tell("if score @s dl_story matches 2 if score @s dl_story_choice1 matches 1..", "“抄本已经交出去了，别回头。”", "gray"),
        cond_tell("if score @s dl_story_choice1 matches 1 if score @s dl_story matches 3..", "“史莱克的门卫老周嘴严，抄本交给他们不会走漏风声。”", "gray"),
        cond_tell("if score @s dl_story_choice1 matches 2 if score @s dl_story matches 3..", "“武魂城档案库……希望沈墨那小子还活着。”", "gray"),
        cond_tell("if score @s dl_story_choice1 matches 3 if score @s dl_story matches 3..", "“抄本留自己手里，胆子不小。那就别让它离开你的视线。”", "yellow"),
        cond_tell("if score @s dl_story matches 3..14", "“记住，名单上最危险的不是黑袍人，是那些藏在白衣后面的人。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“灯火没灭，说明你走对了。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_watchman.mcfunction", L)

    # ---- 柳三变 ----
    L = [
        tell("===== 索托说书人 · 柳三变 =====", "gold", True),
        tell("“客官，听一段书再走？今日讲的是武魂殿白衣下的黑影。”", "white"),
        cond_tell("if score @s dl_story matches 0..2", "“血信出圣魂，暗鳞落诺丁。这书啊，才刚起了个头。”", "gray"),
        cond_tell("if score @s dl_story matches 3..6", "“星斗湖畔芦苇荡，夜半黑井藏魂光。采药姑娘阿萝、守林人石伯，都是明白人。”", "gray"),
        cond_tell("if score @s dl_story matches 7..10", "“天斗城头风紧，七宝药庐灯寒，武魂城里卷宗如山。台中老仆扫了四十年地，什么灰尘没见过？”", "gray"),
        cond_tell("if score @s dl_story matches 11", "“路有千条，命只一条。选哪条，都得自己走完。”", "gray"),
        cond_tell("if score @s dl_story matches 12..14", "“黑市尽头血雾深，腥红魂核待归人。影七那小子，可不是好惹的。”", "gray"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 1", "“结局①破晓之盟：史莱克与唐门将蚀魂计划公之于众，底层魂师拿回了自己的魂力。好结局，好结局。”", "green"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 2", "“结局②武魂新序：武魂殿换了新规矩，平民魂师也能登堂议事。说书人我头回觉得，这世道还有救。”", "aqua"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 3", "“结局③修罗新王：魂核入体，血雾称臣。是王是魔？各位看官，且听下回分解。”", "dark_red"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 4", "“结局④自由之魂：不归史莱克，不归武魂殿，也不归杀戮之都。天地辽阔，这才是自由魂师。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_teller.mcfunction", L)

    # ---- 老周 ----
    L = [
        tell("===== 史莱克门卫 · 老周 =====", "gold", True),
        tell("老周抱臂站在门口，上下打量你：“史莱克不收怂包。有事说事。”", "white"),
        cond_tell("if score @s dl_story matches 3.. if score @s dl_story_choice1 matches 1", "老周看到那卷抄本，神色郑重起来：“弗兰德院长会记住这件事。史莱克欠你一个人情。”", "green"),
        cond_tell("if score @s dl_story matches 3.. if score @s dl_story_choice1 matches 1 unless entity @s[tag=dl_gift_story_shrek]", "“这个你拿着，别推辞。”", "gray"),
        cond_btn("if score @s dl_story matches 3.. if score @s dl_story_choice1 matches 1 unless entity @s[tag=dl_gift_story_shrek]", "[领取史莱克的谢礼]", 227, "仅选择“交给史莱克”后可领取", "green"),
        cond_tell("if score @s dl_story matches 0..2", "“史莱克的招生在城里，往里走。别在这儿堵门。”", "gray"),
        cond_tell("if score @s dl_story_choice1 matches 0..2 if score @s dl_story matches 3..", "“星斗大森林最近不太平，风头紧就少往深处跑。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“路走完了？史莱克的大门永远向敢扛事的人开着。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_gatekeeper.mcfunction", L)

    # ---- 阿萝 ----
    L = [
        tell("===== 星斗采药姑娘 · 阿萝 =====", "gold", True),
        tell("阿萝把沾着露水的药草放进竹篓：“星斗大森林的药材最近都带着股怪味。”", "white"),
        cond_tell("if score @s dl_story matches 0..2", "“你有事就去湖边找石伯。别在林子边缘乱转，夜里不太平。”", "gray"),
        cond_btn("if score @s dl_story matches 3", "[听阿萝讲星斗湖的异常]", 207, "了解星斗湖畔的黑袍人，前往石伯处", "aqua"),
        cond_tell("if score @s dl_story matches 4..6", "“石伯就在湖边，他认得那些人的脚印。”", "gray"),
        cond_tell("if score @s dl_story matches 7..", "“星斗湖边的黑井封住了，水又清了。谢谢你。”", "green"),
        cond_tell("if score @s dl_story matches 15", "“你身上的血腥味淡了，药草味倒是多了。挺好。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_herbalist.mcfunction", L)

    # ---- 石伯 ----
    L = [
        tell("===== 星斗湖守林人 · 石伯 =====", "gold", True),
        tell("石伯坐在湖边的树桩上，慢慢磕了磕烟杆：“湖水藏不住事。”", "white"),
        cond_tell("if score @s dl_story matches 0..3", "“湖边风大，没什么好看的。去找阿萝吧，她懂这林子的脾气。”", "gray"),
        cond_btn("if score @s dl_story matches 4", "[听石伯说明湖畔营地（接取清剿）]", 208, "了解湖畔营地的 3 名蚀魂卫", "aqua"),
        cond_btn("if score @s dl_story matches 5", "[清剿湖畔蚀魂营地（3 名蚀魂卫）]", 209, "在星斗湖畔召集战斗", "red"),
        cond_btn("if score @s dl_story matches 6", "[向石伯复命]", 208, "完成清剿后领取线索与奖励", "green"),
        cond_tell("if score @s dl_story matches 7..", "“天斗城秦岳是我老友。替我把这桩事查到底。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“星斗湖的水清了，你什么时候想回来坐坐都行。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_warden.mcfunction", L)

    # ---- 秦岳 ----
    L = [
        tell("===== 天斗禁卫统领 · 秦岳 =====", "gold", True),
        tell("秦岳手按刀柄，铠甲在城门口铿锵作响：“天斗城不是撒野的地方。”", "white"),
        cond_tell("if score @s dl_story matches 0..6", "“禁卫正在巡城。没有凭证，别挡道。”", "gray"),
        cond_btn("if score @s dl_story matches 7", "[交出石伯的木牌并说明来意]", 210, "接到七宝药庐的线索", "aqua"),
        cond_tell("if score @s dl_story matches 8..", "“七宝药庐的侍女青禾是我的人。找到她，别惊动宗门长老。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“天斗城欠你一份军功。以后有事，报我的名字。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_captain.mcfunction", L)

    # ---- 青禾 ----
    L = [
        tell("===== 七宝药庐侍女 · 青禾 =====", "gold", True),
        tell("青禾把药杵放下，轻声问：“客人是来抓药，还是来打听事？”", "white"),
        cond_tell("if score @s dl_story matches 0..7", "“药庐重地，闲人勿近。若有事，请先去天斗城找秦统领。”", "gray"),
        cond_btn("if score @s dl_story matches 8 if entity @s[tag=!dl_story_qinghe_heard]", "[听青禾讲药庐失窃案]", 211, "了解凝魂露失窃与蚀魂计划的关联", "aqua"),
        cond_tell("if score @s dl_story matches 8 if entity @s[tag=dl_story_qinghe_heard] if score @s dl_story_choice2 matches 0", "青禾把证据摆在桌上：“交给谁，由你决定。”", "gray"),
        "execute if score @s dl_story matches 8 if entity @s[tag=dl_story_qinghe_heard] if score @s dl_story_choice2 matches 0 run function douluo:gameplay/storyline/choice2_menu",
        cond_tell("if score @s dl_story_choice2 matches 1 if score @s dl_story matches 9..", "“证据到了皇室手里，秦统领就能名正言顺地查案了。”", "gray"),
        cond_tell("if score @s dl_story_choice2 matches 2 if score @s dl_story matches 9..", "“宗门自查……希望宁宗主能顶住压力。”", "gray"),
        cond_tell("if score @s dl_story_choice2 matches 3 if score @s dl_story matches 9..", "“证据烧了，他们暂时不会提防你。可我心里总不踏实。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“药庐的凝魂露又能正常出售了。谢谢你，自由魂师。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_apothecary.mcfunction", L)

    # ---- 沈墨 ----
    L = [
        tell("===== 武魂城档案官 · 沈墨 =====", "gold", True),
        tell("沈墨从卷宗堆里抬起头，推了推眼镜：“小声点，这里隔墙有耳。”", "white"),
        cond_tell("if score @s dl_story matches 0..8", "“档案库不接待闲人。有调阅令再来。”", "gray"),
        cond_btn("if score @s dl_story matches 9", "[请沈墨核对蚀魂计划的卷宗编号]", 215, "查出教皇殿内务府与扫地老仆陈伯的线索", "aqua"),
        cond_tell("if score @s dl_story matches 9.. if score @s dl_story_choice1 matches 2", "沈墨压低声音：“抄本我收到了。你选武魂殿，也许比选谁都危险。”", "aqua"),
        cond_btn("if score @s dl_story matches 9.. if score @s dl_story_choice1 matches 2 unless entity @s[tag=dl_gift_story_wuhun]", "[领取沈墨的档案库补给]", 230, "仅选择“寄往武魂城档案库”后可领取", "aqua"),
        cond_tell("if score @s dl_story matches 10..", "“陈伯在教皇殿扫地。他什么都知道，只是不说。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“卷宗已经解封。历史会记住今天。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_archivist.mcfunction", L)

    # ---- 陈伯 ----
    L = [
        tell("===== 教皇殿扫地老仆 · 陈伯 =====", "gold", True),
        tell("陈伯不紧不慢地扫着台阶：“年轻人，走路轻些，别惊了殿里的贵人。”", "white"),
        cond_tell("if score @s dl_story matches 0..9", "“教皇殿的灰尘，扫了四十年也扫不干净。你若有心，先去武魂城档案库问问沈墨吧。”", "gray"),
        cond_btn("if score @s dl_story matches 10 if entity @s[tag=!dl_story_chenbo_heard]", "[请陈伯说出教皇殿里的真相]", 216, "听陈伯揭示蚀魂计划的真相", "aqua"),
        cond_tell("if score @s dl_story matches 11 if score @s dl_story_path matches 0", "“路已经摆在面前。选吧。”", "gray"),
        "execute if score @s dl_story matches 11 if score @s dl_story_path matches 0 run function douluo:gameplay/storyline/choice_path_menu",
        cond_tell("if score @s dl_story matches 12..14 if score @s dl_story_path matches 1", "“史莱克的人已经收到信了。去吧，孩子，别让夜溟跑回教皇殿。”", "green"),
        cond_tell("if score @s dl_story matches 12..14 if score @s dl_story_path matches 2", "“腰牌收好。从里面扳倒他们，比从外面砸门更难，也更彻底。”", "aqua"),
        cond_tell("if score @s dl_story matches 12..14 if score @s dl_story_path matches 3", "“影七会帮你，但杀戮之都从不做亏本买卖。自己留神。”", "red"),
        cond_tell("if score @s dl_story matches 12..14 if score @s dl_story_path matches 4", "“独行的人，连影子都会背叛。可你偏要走这条路……那就走到底。”", "yellow"),
        cond_tell("if score @s dl_story matches 15", "“扫了四十年地，今天总算看见殿里的灰尘被扫出去一次。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_servant.mcfunction", L)

    # ---- 海月 ----
    L = [
        tell("===== 海神岛守灯巫女 · 海月 =====", "gold", True),
        tell("海月守着一盏长明海灯，灯火在无风的海夜里微微摇晃。", "white"),
        cond_tell("if score @s dl_story matches 0..11", "“海灯只为该亮的人亮。等你走完了该走的路，再来海神岛吧。”", "gray"),
        cond_tell("if score @s dl_story matches 12.. if score @s dl_story_path matches 1..3", "“你的路不在这里。海灯照着你，但不会替你挡刀。”", "gray"),
        "execute if score @s dl_story_path matches 4 run function douluo:gameplay/storyline/gift_haishen",
        cond_tell("if score @s dl_story_end matches 4", "“自由之魂。海灯会记得你，海神岛也会。”", "yellow"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 1..3", "“你选了一条很重的路。愿海风替你分担一点。”", "aqua"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_lampkeeper.mcfunction", L)

    # ---- 白霜 ----
    L = [
        tell("===== 极北雪原斥候 · 白霜 =====", "gold", True),
        tell("白霜呵出一口白雾，把雪镜推到额头上：“这里离冰帝的领地不远，别乱跑。”", "white"),
        cond_tell("if score @s dl_story matches 0..6", "“雪原最近有黑袍人的脚印往南去了。等你查到星斗湖，再来问我。”", "gray"),
        cond_tell("if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice]", "“往南去天斗城的话，带点补给。北边的规矩，活着比什么都重要。”", "white"),
        cond_btn("if score @s dl_story matches 7.. unless entity @s[tag=dl_gift_story_ice]", "[领取白霜的雪原补给]", 229, "仅主线推进到第三章后可领取", "white"),
        cond_tell("if score @s dl_story matches 7.. if entity @s[tag=dl_gift_story_ice]", "“补给省着点用。雪原的夜里，可没人给你送第二包。”", "gray"),
        cond_tell("if score @s dl_story matches 15", "“风雪停了。你也该继续往前走了。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_scout.mcfunction", L)

    # ---- 影七 ----
    L = [
        tell("===== 杀戮密探 · 影七 =====", "gold", True),
        tell("影七戴着宽檐帽，半张脸隐在黑市阴影里：“不该问的别问。”", "white"),
        cond_tell("if score @s dl_story matches 0..11", "“等你带着该来的消息，再来黑市找我。”", "gray"),
        cond_btn("if score @s dl_story matches 12", "[请影七带路，开启终章决战]", 221, "面对蚀魂化身·夜溟（500 点生命）", "red"),
        cond_tell("if score @s dl_story matches 13", "“夜溟就在你身后。活着回来，再谈魂核的归属。”", "red"),
        cond_tell("if score @s dl_story matches 14 if score @s dl_story_final matches 0", "“夜溟已经倒了。腥红魂核就在这儿——决定吧。”", "yellow"),
        "execute if score @s dl_story matches 14 if score @s dl_story_final matches 0 run function douluo:gameplay/storyline/final_menu",
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 1", "“破晓了。史莱克的人已经在黑市外接应，走吧。”", "green"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 2", "“武魂殿那边我会替你盯着。新序，从今天开始。”", "aqua"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 3", "影七单膝跪地：“修罗新王。血雾听您号令。”", "dark_red"),
        cond_tell("if score @s dl_story matches 15 if score @s dl_story_end matches 4", "“你果然没把魂核交给任何人。自由魂师，后会有期。”", "yellow"),
        BUTTON_STATUS(),
    ]
    write("gameplay/story/talk_spy.mcfunction", L)

    # ---- 陈伯首次揭示改用专用函数，talk_servant 中的 216 路由改到 reveal_chenbo ----
    # 直接让 dispatch 216 指向 reveal_chenbo，并给 reveal_chenbo 增加前置与完成提示
    write("gameplay/storyline/reveal_chenbo_entry.mcfunction", [
        "execute unless score @s dl_story matches 10 run " + tell("现在还没有到听陈伯揭示真相的时候。", "gray"),
        "execute if score @s dl_story matches 10 if entity @s[tag=dl_story_chenbo_heard] run function douluo:gameplay/storyline/status",
        "execute if score @s dl_story matches 10 if entity @s[tag=!dl_story_chenbo_heard] run tag @s remove dl_story_chenbo_heard",
        "execute if score @s dl_story matches 10 if entity @s[tag=!dl_story_chenbo_heard] run function douluo:gameplay/storyline/reveal_chenbo",
    ])


# ============================================================
# 四、作弊 / 重置 / 清理函数
# ============================================================
def build_cheats():
    L = [
        "scoreboard players set @s dl_story 0",
        "scoreboard players set @s dl_story_choice1 0",
        "scoreboard players set @s dl_story_choice2 0",
        "scoreboard players set @s dl_story_path 0",
        "scoreboard players set @s dl_story_final 0",
        "scoreboard players set @s dl_story_end 0",
        "tag @s remove dl_story_letter_shown",
        "tag @s remove dl_story_qinghe_heard",
        "tag @s remove dl_story_chenbo_heard",
        "tag @s remove dl_story_clear_tag",
        "tag @s remove dl_story_boss_fight",
        "tag @s remove dl_story_done",
        "tag @s remove dl_story_end_1",
        "tag @s remove dl_story_end_2",
        "tag @s remove dl_story_end_3",
        "tag @s remove dl_story_end_4",
        "tag @s remove dl_gift_story_shrek",
        "tag @s remove dl_gift_story_wuhun",
        "tag @s remove dl_gift_story_haishen",
        "tag @s remove dl_gift_story_ice",
        "execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_foe]",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]",
        tell("===== 主线《蚀魂暗线》已重置 =====", "gold", True),
        tell("所有阶段、分支选择、结局、临时标签与营地/Boss 实体已清空；可以重新从第一章开始。", "gray"),
        BUTTON_STATUS(),
    ]
    write("gameplay/storyline/cheat_reset.mcfunction", L)

    write("gameplay/storyline/cheat_reach_final_choice.mcfunction", [
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]",
        "execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]",
        "tag @s remove dl_story_boss_fight",
        "tag @s remove dl_story_clear_tag",
        "tag @s remove dl_story_done",
        "tag @s remove dl_story_end_1",
        "tag @s remove dl_story_end_2",
        "tag @s remove dl_story_end_3",
        "tag @s remove dl_story_end_4",
        "scoreboard players set @s dl_story_final 0",
        "scoreboard players set @s dl_story_end 0",
        "scoreboard players set @s dl_story 14",
        "execute as @s run function douluo:gameplay/storyline/final_menu",
        tell("===== 已跳至终章抉择 =====", "gold", True),
        tell("已模拟击败蚀魂化身·夜溟，并清理 Boss 实体、重置最终选择与结局记录；直接在上方三选中作出最终决定。", "gray"),
        tell("若尚未选过道路，请先重置后用正常流程在陈伯处选路（否则“摧毁魂核”会按结局④自由之魂结算）。", "yellow"),
        BUTTON_STATUS(),
    ])

    # help_cheats/storyline.mcfunction
    L = [
        tell("===== 主线《蚀魂暗线》 · 作弊指令 =====", "gold", True),
        tell("以下每一行都可以直接点击执行对应指令。单人需开启作弊，联机需 OP；黄字为指令用途。", "gray"),
        btn_cmd("[开启主线（设为第 1 章·血信）]", "/scoreboard players set @s dl_story 1", "将主线阶段设为 1：去圣魂村找阿七取染血密函", "aqua"),
        btn_cmd("[跳到第 2 章·诺丁城解读密函]", "/scoreboard players set @s dl_story 2", "设为阶段 2：找霍安解读染血密函", "aqua"),
        btn_cmd("[跳到第 2 章·星斗小镇找阿萝]", "/scoreboard players set @s dl_story 3", "设为阶段 3：去星斗小镇找阿萝", "aqua"),
        btn_cmd("[跳到第 2 章·星斗湖找石伯]", "/scoreboard players set @s dl_story 4", "设为阶段 4：去星斗湖找石伯接清剿委托", "aqua"),
        btn_cmd("[跳到清剿营地阶段（阶段 5）]", "/scoreboard players set @s dl_story 5", "设为阶段 5：与石伯对话后可点击清剿 3 名蚀魂卫", "aqua"),
        btn_cmd("[跳到清剿完成·复命阶段（阶段 6）]", "/scoreboard players set @s dl_story 6", "设为阶段 6：回星斗湖向石伯复命", "aqua"),
        btn_cmd("[跳到第 3 章·天斗城找秦岳]", "/scoreboard players set @s dl_story 7", "设为阶段 7：去天斗城找秦岳", "aqua"),
        btn_cmd("[跳到第 3 章·七宝药庐找青禾]", "/scoreboard players set @s dl_story 8", "设为阶段 8：去七宝药庐找青禾（需先听她讲述）", "aqua"),
        btn_cmd("[跳到第 4 章·武魂城找沈墨]", "/scoreboard players set @s dl_story 9", "设为阶段 9：去武魂城找档案官沈墨", "aqua"),
        btn_cmd("[跳到第 4 章·教皇殿找陈伯]", "/scoreboard players set @s dl_story 10", "设为阶段 10：去教皇殿找扫地老仆陈伯", "aqua"),
        btn_cmd("[跳到第 4 章·陈伯选路（阶段 11）]", "/scoreboard players set @s dl_story 11", "设为阶段 11：与陈伯对话后选择四条道路之一", "aqua"),
        btn_cmd("[跳到终章·影七对话]", "/scoreboard players set @s dl_story 12", "设为阶段 12：去杀戮之都黑市找影七（未选路时摧毁魂核按结局④自由之魂结算）", "aqua"),
        btn_cmd("[模拟击败蚀魂化身·进入终章抉择]", "/function douluo:gameplay/storyline/cheat_reach_final_choice", "清理蚀魂化身并直接进入最终三选", "red"),
        btn_cmd("[重置整个主线与所有分支]", "/function douluo:gameplay/storyline/cheat_reset", "清空全部主线进度、选择、结局、标签并清理战斗实体", "red"),
        btn_cmd("[查看主线进度]", "/trigger dl_trigger set 15", "随时打开《蚀魂暗线》进度面板", "yellow"),
        btn_cmd("[返回作弊指令大全]", "/function douluo:gameplay/help_cheats", "回到作弊指令分类首页", "gold"),
    ]
    write("gameplay/help_cheats/storyline.mcfunction", L)


# ============================================================
# 五、增量写入其它文件
# ============================================================
def strip_block(lines, begin=BEGIN, end=END):
    out, skip = [], False
    for line in lines:
        if line.strip() == begin:
            skip = True
            continue
        if line.strip() == end:
            skip = False
            continue
        if not skip:
            out.append(line)
    return out


def insert_block_before(path, block, anchor_substr):
    lines = path.read_text(encoding="utf-8").splitlines()
    lines = strip_block(lines)
    idx = len(lines)
    for i, l in enumerate(lines):
        if anchor_substr in l:
            idx = i
            break
    new = lines[:idx] + [BEGIN] + block + [END] + lines[idx:]
    path.write_text("\n".join(new) + "\n", encoding="utf-8")


def append_block(path, block):
    lines = strip_block(path.read_text(encoding="utf-8").splitlines())
    while lines and lines[-1].strip() == "":
        lines.pop()
    lines += [BEGIN] + block + [END]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_gameplay_integration():
    # 1) load
    load = GAME / "load.mcfunction"
    block = [
        "scoreboard objectives add dl_story dummy",
        "scoreboard objectives add dl_story_choice1 dummy",
        "scoreboard objectives add dl_story_choice2 dummy",
        "scoreboard objectives add dl_story_path dummy",
        "scoreboard objectives add dl_story_final dummy",
        "scoreboard objectives add dl_story_end dummy",
        "function douluo:gameplay/storyline/load_init",
    ]
    insert_block_before(load, block, "scoreboard players set #v17_dedupe dl_tick 0")

    # 2) scan：插在末尾 prompt 触发之前
    block = []
    for npc in NPCS:
        block.append(
            f"execute at @s if entity @e[type=minecraft:marker,tag=dl_story_{npc['key']},distance=..5] run scoreboard players set @s dl_story_near {npc['trig']}"
        )
    insert_block_before(STORY / "scan.mcfunction", block, "execute unless score @s dl_story_near = @s dl_story_shown")

    # 3) prompt_show：追加
    block = []
    for npc in NPCS:
        tr = npc["trig"]
        click = {
            "text": f"[与{npc['full']}对话] ",
            "color": "gold",
            "bold": True,
            "italic": False,
            "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {tr}"},
            "hoverEvent": {"action": "show_text", "contents": f"点击与{npc['full']}（{npc['loc']}）对话"},
        }
        tail = {"text": f"「{npc['full']}」{npc['loc']}", "italic": False, "color": "gray"}
        action = f"§e[对话界面] 与{npc['name']}对话"
        block += [
            f"execute if score @s dl_story_near matches {tr} run tellraw @s [{js(click)},{js(tail)}]",
            f"execute if score @s dl_story_near matches {tr} run title @s actionbar [{js(comp(action, 'yellow'))}]",
            f"execute if score @s dl_story_near matches {tr} run scoreboard players set @s dl_story_shown {tr}",
        ]
    append_block(STORY / "prompt_show.mcfunction", block)

    # 4) talk_dispatch：追加 120..134
    block = []
    for npc in NPCS:
        block.append(f"execute if score @s dl_trigger matches {npc['trig']} run function douluo:gameplay/story/{npc['talk']}")
    append_block(STORY / "talk_dispatch.mcfunction", block)

    # 5) player/trigger：插入分发
    block = [
        "execute if score @s dl_trigger matches 15 run function douluo:gameplay/storyline/status",
        "execute if score @s dl_trigger matches 120..134 run function douluo:gameplay/story/talk_dispatch",
        "execute if score @s dl_trigger matches 200..230 run function douluo:gameplay/storyline/dispatch",
    ]
    insert_block_before(GAME / "player" / "trigger.mcfunction", block, "scoreboard players set @s dl_trigger 0")

    # 6) global/second_tick：追加 ensure 与 storyline/second_tick
    block = []
    for npc in NPCS:
        x, y, z = npc["pos"]
        block.append(
            f"execute as @a at @s if dimension {npc['dim']} positioned {fmt(x)} {fmt(y)} {fmt(z)} if entity @s[distance=..48] run function douluo:gameplay/story/ensure_story_{npc['key']}"
        )
    block.append("function douluo:gameplay/storyline/second_tick")
    append_block(GAME / "global" / "second_tick.mcfunction", block)

    # 7) help：追加主线提示与帮助按钮
    block = [
        tell("===== v35 新增：剧情 NPC · 主线《蚀魂暗线》· 金魂币酒馆 =====", "gold", True),
        tell("⑱ 新增 15 位常驻剧情 NPC（酒馆老板血玛丽、老杰克、阿七、霍安、柳三变、老周、阿萝、石伯、秦岳、青禾、沈墨、陈伯、海月、白霜、影七）：靠近 5 格自动弹出可点击对话界面；每人都有随主线阶段变化的台词与指引。", "white"),
        tell("⑲ 五章主线《蚀魂暗线》：在圣魂村找老杰克（或酒馆找血玛丽）开启；包含 2 次永久路线选择、4 条终章道路与 4 个结局，结局奖励只能领取一次。随时点击下方按钮查看进度与下一步目标。", "white"),
        tell("⑳ 酒馆兑换调整：血腥玛丽改为 1 枚金魂币兑换（不再是金锭）；与酒馆老板·血玛丽对话点击按钮即可兑换，不依赖原版村民交易。", "yellow"),
        btn("[查看主线《蚀魂暗线》进度]", 15, "查看当前章节、已做选择与下一步目标", "aqua"),
        btn_cmd("[打开主线作弊指令]", "/function douluo:gameplay/help_cheats/storyline", "跳关、模拟击败 Boss、重置主线与查看进度", "red"),
    ]
    append_block(GAME / "help.mcfunction", block)

    # 8) help_cheats 首页追加主线按钮
    block = [
        btn_cmd("[⑩ 主线《蚀魂暗线》· 剧情作弊]", "/function douluo:gameplay/help_cheats/storyline", "跳关、模拟击败蚀魂化身、重置主线与进度查看", "gold"),
    ]
    append_block(GAME / "help_cheats.mcfunction", block)

    # 9) setup/npc_list 追加新 NPC 坐标
    npc_list = GAME / "setup" / "npc_list.mcfunction"
    block = [tell(f"【主线NPC】{n['full']}：{fmt(n['pos'][0])}, {fmt(n['pos'][1])}, {fmt(n['pos'][2])}（{n['loc']}）", "gold") for n in NPCS]
    append_block(npc_list, block)


# ============================================================
# 六、主流程
# ============================================================
def main():
    # 备份数据包源
    ts = time.strftime("%Y%m%d_%H%M%S")
    bak = ROOT / "work_gameplay" / "backup" / f"pre_v126_story_{ts}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copytree(DP, bak / "datapack_douluo_gameplay", dirs_exist_ok=True)
    rp = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
    # 仅备份 amethyst_shard 与新增模型文件所在目录（不复制整个资源包以省时）
    (bak / "resourcepack_models_item").mkdir(parents=True, exist_ok=True)
    for f in (rp / "assets" / "douluo" / "models" / "item").glob("npc_story_*.json"):
        shutil.copy2(f, bak / "resourcepack_models_item" / f.name)
    for f in (rp / "assets" / "douluo" / "textures" / "item").glob("npc_story_*.png"):
        shutil.copy2(f, bak / "resourcepack_models_item" / f.name)
    shutil.copy2(rp / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json", bak / "resourcepack_models_item" / "amethyst_shard.json")
    print("BACKUP:", bak)

    # 生成 ensure
    for i, npc in enumerate(NPCS):
        write(f"gameplay/story/ensure_story_{npc['key']}.mcfunction", ensure_lines(npc, 7027 + i))

    # 生成主线函数
    build_load_init()
    build_status()
    build_dispatch()
    build_start()
    build_ch1_ch2()
    build_final_and_endings()
    build_tavern_and_gifts()
    build_talks()

    # 单独文件：tavern_fix（供 load 可选，不在 load 直接调，由ensure调用内联）
    write("gameplay/storyline/tavern_fix.mcfunction", [
        "execute in minecraft:overworld if block 1146 88 -2986 minecraft:oak_sign run data merge block 1146 88 -2986 " + TAVERN_SIGN_NBT,
        "execute in minecraft:overworld if block 1146 88 -2986 minecraft:oak_sign run scoreboard players set #v35_tavern_fix dl_tmp 1",
    ])

    # second_tick
    write("gameplay/storyline/second_tick.mcfunction", [
        "scoreboard players add @a dl_story 0",
        "scoreboard players add @a dl_story_choice1 0",
        "scoreboard players add @a dl_story_choice2 0",
        "scoreboard players add @a dl_story_path 0",
        "scoreboard players add @a dl_story_final 0",
        "scoreboard players add @a dl_story_end 0",
        "execute as @a[tag=dl_story_clear_tag] at @s if dimension minecraft:overworld if score @s dl_story matches 5 unless entity @e[type=!minecraft:player,tag=dl_story_foe,distance=..160] run function douluo:gameplay/storyline/camp_done",
        "execute as @a[tag=dl_story_boss_fight] at @s if dimension douluo:slaughter_city if score @s dl_story matches 13 unless entity @e[type=!minecraft:player,tag=dl_story_boss,distance=..160] run function douluo:gameplay/storyline/final_win",
    ])

    # dispatch 中 216 改指 reveal_chenbo_entry；并确认 step10_chenbo 旧函数保留不用于入口
    p = STORYLINE / "dispatch.mcfunction"
    p.write_text(p.read_text(encoding="utf-8").replace("storyline/step10_chenbo", "storyline/reveal_chenbo_entry"), encoding="utf-8")

    # 修正 reveal_chenbo_entry 的 tag 顺序（先判断未听再执行）
    write("gameplay/storyline/reveal_chenbo_entry.mcfunction", [
        "execute unless score @s dl_story matches 10 run " + tell("现在还没有到听陈伯揭示真相的时候。", "gray"),
        "execute if score @s dl_story matches 10 if entity @s[tag=dl_story_chenbo_heard] run function douluo:gameplay/storyline/status",
        "execute if score @s dl_story matches 10 if entity @s[tag=!dl_story_chenbo_heard] run function douluo:gameplay/storyline/reveal_chenbo",
    ])

    build_cheats()
    build_gameplay_integration()

    # 补：reveal_chenbo 里已把 tag 加上后再看 dialog；正确
    # 快速静态检查：每个 run function / function 引用的目标文件存在
    missing = []
    import re
    for f in FUN.rglob("*.mcfunction"):
        for m in re.finditer(r"function (douluo:gameplay/[a-z0-9_/]+)", f.read_text(encoding="utf-8")):
            ref = m.group(1)
            rel = ref.removeprefix("douluo:").split("/")
            # 数据包函数路径：data/douluo/functions/<...>.mcfunction
            target = FUN.joinpath(*rel).with_suffix(".mcfunction")
            if not target.exists() and not ref.endswith("ensure_") and "/items/refund/" not in ref:
                missing.append((str(f), ref))
    print("MISSING FUNCTIONS:", len(missing))
    for x in missing[:30]:
        print("  ", x)
    assert not missing, "missing function refs!"


if __name__ == "__main__":
    main()
