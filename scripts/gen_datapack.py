# -*- coding: utf-8 -*-
"""生成 douluo_gameplay 数据包：魂师系统、觉醒、魂环、魂技、附体/真身、猎魂、任务进度。"""
import json
import math
import shutil
from pathlib import Path

from dl_data import (COMMON_BY_CMD, COMMON_ITEMS, DIRECTIONS, DIRECTION_POOL, MARK_CMD_BASE,
                     RING_TIERS, SKILL_CD, SKILL_MANA_COST, SKILL_TOKEN_CMD, WUHUN, WUHUN_BY_ID)
from dl_skills import OPS
from dl_skills6 import OPS6
from dl_quests import CHAPTERS

ORD_CN = "一二三四五六七八九十"
SLOT_CN = "①②③④⑤⑥⑦⑧⑨⑩"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "datapack" / "douluo_gameplay"
DATA = ROOT / "data"

if ROOT.exists():
    # 某些 Windows 环境下目录可能被临时句柄占用：逐项删除，失败项跳过（同名文件会被覆盖）
    for _p in sorted(ROOT.rglob("*"), key=lambda x: len(x.parts), reverse=True):
        try:
            _p.unlink() if _p.is_file() else _p.rmdir()
        except OSError:
            pass
else:
    ROOT.mkdir(parents=True, exist_ok=True)

OVERWORLD_BIOMES = [
    "balake_city", "binghuo", "gengxin_city", "haima_pillar", "haishen_dian", "haishen_island",
    "hanhai_city", "haoshan_village", "haotian", "hunt_soul_forest", "jialing_pass", "jiaohuang_dian",
    "jibei", "landian", "lanshi", "longxing_city", "luori_forest", "nuoding_city", "qibao",
    "royal_hunt", "shalu_town", "shenghun_village", "shrek_academy", "suotuo_city", "tangmen",
    "tiandou_arena", "tiandou_auction", "tiandou_city", "tiandou_college", "tiandou_palace",
    "wuhun_city", "wuhun_shengdian", "xiangjia", "xierweisi_city", "xilu_city", "xingdou_forest",
    "xingdou_lake", "xingdou_town", "xingluo_city", "xingluo_palace", "yuexuan", "zizhen_island",
]
assert len(OVERWORLD_BIOMES) == 42


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def qarg(obj):
    # 命令参数（tellraw / title）要求原始 JSON，不能包裹单引号
    return js(obj)


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def fn(name, lines):
    write("data/douluo/functions/gameplay/" + name + ".mcfunction", "\n".join(lines) + "\n")


def adv_json(rel, trigger="minecraft:impossible", conditions=None, rewards=None):
    crit = {"granted": {"trigger": trigger}}
    if conditions is not None:
        crit["granted"]["conditions"] = conditions
    obj = {"criteria": crit}
    if rewards:
        obj["rewards"] = {"function": rewards}
    write("data/douluo/advancements/" + rel + ".json", js(obj) + "\n")


def jtext(text, color=None, bold=False, italic=False):
    d = {"text": text, "italic": italic}
    if color:
        d["color"] = color
    if bold:
        d["bold"] = True
    return d


def tell(target, comp):
    return "tellraw " + target + " " + qarg(comp)


def title(target, kind, comp):
    if kind == "times":
        return f"title {target} times {comp}"
    return f"title {target} {kind} " + qarg(comp)


def give_custom(target, cmd, name, color, lore, count=1):
    disp = "Name:'" + js(jtext(name, color)) + "'"
    if lore:
        disp += ",Lore:[" + ",".join("'" + js(jtext(x, "gray")) + "'" for x in lore) + "]"
    nbt = "{CustomModelData:" + str(cmd) + ",display:{" + disp + "}}"
    return f"give {target} minecraft:snowball{nbt} {count}"


def give_item(target, key, count=1):
    item_id, cmd, name, color, lore, _model = COMMON_ITEMS[key]
    return give_custom(target, cmd, name, color, lore, count)


def ring_give(target, tier):
    t, cname, color, cmd = RING_TIERS[tier - 1]
    return give_custom(target, int(cmd), f"{cname}魂环", "white" if tier == 1 else ("yellow" if tier == 2 else ("light_purple" if tier == 3 else ("dark_purple" if tier == 4 else "red"))),
                       ["右键吸收 · 自动占据下一魂环位", "需魂力达到：下一环位 × 10"], 1)


WEAPON_WUHUN = {1, 5}
FLOAT_WUHUN = {7, 10, 13, 14, 15}


def mark_item(id_):
    w = WUHUN_BY_ID[id_]
    dname = DIRECTIONS[w["dir"]][0]
    if id_ in WEAPON_WUHUN:
        lore = [f"{dname} · {w['desc']}", "器武魂 · 持印左键：近战攻击（伤害随魂力成长）",
                "右键：武魂护体", "潜行 + 右键：武魂真身（第四魂环解锁）"]
    elif id_ in FLOAT_WUHUN:
        lore = [f"{dname} · {w['desc']}", "右键：在前方悬浮释放武魂",
                "潜行 + 右键：武魂真身（第四魂环解锁）"]
    else:
        lore = [f"{dname} · {w['desc']}", "兽武魂 · 右键：披上元素武魂铠甲",
                "潜行 + 右键：武魂真身（第四魂环解锁）"]
    return give_custom("@s", MARK_CMD_BASE + id_, f"武魂印记·{w['name']}", "gold", lore, 1)


def badge_item():
    return give_custom("@s", 2211, "魂师徽章", "gold",
                       ["右键：快速修炼，提升魂力", "按 C：打开魂师面板"], 1)


def bell():
    return "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.55 1.4"


# ====================================================================== 物品函数
for id_, w in WUHUN_BY_ID.items():
    # v15：武魂印记已取消（改为 G 键一键召唤/变身），不再生成 mark_* 物品函数
    for slot in range(1, 11):
        sname = w["skills"][slot - 1]
        give_tok = give_custom("@s", SKILL_TOKEN_CMD[slot],
                               f"第{ORD_CN[slot - 1]}魂技·{sname}", DIRECTIONS[w["dir"]][1],
                               [f"{w['name']} · 魂技 {slot}/10", f"右键释放 · 冷却 {SKILL_CD[slot] // 20} 秒"], 1)
        fn(f"items/skill/item_{id_}_{slot}", [give_tok])
        fn(f"items/refund/skill_{id_}_{slot}", [give_tok])
        fn(f"items/skill/give_{id_}_{slot}", [
            # v10：魂技改为数字键/轮盘直接释放，吸收魂环时只解锁不再发放令牌
            tell("@s", jtext(f"解锁第{ORD_CN[slot - 1]}魂技：{sname}！", DIRECTIONS[w["dir"]][1], True)),
            tell("@s", jtext(f"按数字键 {slot}（或长按 R 打开魂技轮盘选择第 {slot} 格）释放。", "gray")),
        ])

for tier, _, _, cmd in RING_TIERS:
    fn(f"items/refund/ring_{tier}", [ring_give("@s", tier)])

for key, (item_id, cmd, name, color, lore, model) in COMMON_ITEMS.items():
    fn(f"items/refund/common_{key}", [give_item("@s", key, 1)])

fn("items/give_book", [
    "give @s ftbquests:book 1",
    tell("@s", jtext("已发放《斗罗大陆任务书》，右键任务书即可打开（默认快捷键 L）。", "gold")),
])
fn("items/give_awaken", [
    "execute if score @s dl_awakened matches 1 run " + tell("@s", jtext("你已经觉醒武魂。", "red")),
    "execute unless score @s dl_awakened matches 1 run " + give_item("@s", "awaken_stone", 1),
])

# ====================================================================== 进度 advancement
for rel in ["root", "first_join", "awakened", "meditate_first", "skill_first", "possess", "true_body",
            "hunter_10", "hunter_50", "hunter_200", "explore_10", "explore_20", "explore_all"]:
    adv_json("gameplay/" + rel)
for lv in [10, 20, 30, 40, 50, 60, 70, 80, 90, 99]:
    adv_json(f"gameplay/level_{lv}")
for r in range(1, 10):
    adv_json(f"gameplay/ring_{r}")
adv_json("gameplay/soulbeast_killed", "minecraft:player_killed_entity",
         {"entity": {"nbt": '{Tags:["dl_soulbeast"]}'}})
adv_json("gameplay/shalu/enter", "minecraft:changed_dimension",
         {"to": "douluo:slaughter_city"}, rewards="douluo:gameplay/shalu/on_enter")
adv_json("gameplay/shalu/hundred")

# 潜行判定：1.20.1 的 execute 尚不支持 if predicate，改用潜行时长统计的每刻增量
# （新增 dl_crouch 统计项统计 sneak_time 每刻 +1；player/tick 中计算 dl_sneak_flag，供徽章/武魂印记判断潜行）

# ====================================================================== 标签
write("data/minecraft/tags/functions/load.json", js({"values": ["douluo:gameplay/load"]}) + "\n")
write("data/minecraft/tags/functions/tick.json", js({"values": ["douluo:gameplay/tick"]}) + "\n")

# ====================================================================== load
load_lines = []
objectives_dummy = [
    "dl_power", "dl_realm", "dl_rings", "dl_wuhun", "dl_direction", "dl_awakened", "dl_joined",
    "dl_pid", "dl_tick", "dl_tmp", "dl_tmp_q", "dl_tmp2",
    "dl_cd_meditate", "dl_cd_hunt", "dl_cd_possess", "dl_cd_true", "dl_cd_skill1", "dl_cd_skill2",
    "dl_cd_skill3", "dl_cd_skill4", "dl_cd_skill5", "dl_cd_skill6", "dl_cd_skill7", "dl_cd_skill8",
    "dl_cd_skill9", "dl_cd_skill10", "dl_possess_time", "dl_zhen_time", "dl_shalu_kills", "dl_visited",
    "dl_pvp_prev", "dl_pvp_delta", "dl_const",
    "dl_crouch_prev", "dl_crouch_delta", "dl_sneak_flag",
    # v10：魂力（蓝条）、修炼永久加成镜像、唐三/玄天功进度
    "dl_mana", "dl_mana_max", "dl_mana_regen", "dl_xtg", "dl_tang_san_defeated", "dl_cap", "dl_exp", "dl_exp_need",
] + [f"dl_ring{i}" for i in range(1, 10)] + [f"dl_b{i}" for i in range(1, 43)]
for ob in objectives_dummy:
    load_lines.append(f"scoreboard objectives add {ob} dummy")
load_lines += [
    # 聊天栏点击选项依赖 trigger 类型计分项；旧存档若已生成同名 dummy 项，先移除重建
    "scoreboard objectives remove dl_trigger",
    "scoreboard objectives add dl_trigger trigger",
    "scoreboard objectives add dl_rc minecraft.used:minecraft.snowball",
    "scoreboard objectives add dl_crouch minecraft.custom:minecraft.sneak_time",
    "scoreboard objectives add dl_pvp_kills playerKillCount",
    "scoreboard objectives add dl_mob_kills totalKillCount",
    "scoreboard objectives add dl_deaths deathCount",
]
for c in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 97, 100]:
    load_lines.append(f"scoreboard players set #{c} dl_const {c}")
load_lines += [
    "scoreboard players add #next_pid dl_tmp 0",
    "scoreboard players add #tick dl_tick 0",
    "gamerule keepInventory true",
    "gamerule announceAdvancements false",
    "gamerule doImmediateRespawn true",
    tell("@a", jtext("【斗罗大陆 v17】魂师玩法层已加载：按 C 打开魂师面板，按 G 一键召唤/收回武魂并开启魂环，数字键 1~4 释放魂技，长按 R 呼出左侧魂技栏。", "gold", True)),
    tell("@a", [jtext("输入 ", "gray"), {"text": "/function douluo:gameplay/help", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/help"}, "hoverEvent": {"action": "show_text", "contents": "点击查看魂师玩法帮助"}}, jtext(" 查看玩法说明。", "gray")]),
]
fn("load", load_lines)

# ====================================================================== tick
fn("tick", [
    "scoreboard players add #tick dl_tick 1",
    "scoreboard players enable @a dl_trigger",
    "execute as @a unless score @s dl_joined matches 1 run function douluo:gameplay/player/first_join",
    "execute as @a at @s run function douluo:gameplay/player/tick",
    "execute as @a[scores={dl_trigger=1..999}] at @s run function douluo:gameplay/player/trigger",
    "execute as @a[scores={dl_rc=1..}] at @s run function douluo:gameplay/items/right_click",
    "execute if score #tick dl_tick matches 20.. run function douluo:gameplay/global/second_tick",
    "function douluo:gameplay/models_tick",
])

fn("global/second_tick", [
    "scoreboard players set #tick dl_tick 0",
    "function douluo:gameplay/ring/passive_tick",
    "execute as @a at @s run function douluo:gameplay/visit/check",
    "execute as @a[scores={dl_visited=10..}] at @s unless entity @s[tag=dl_ex10] run function douluo:gameplay/visit/m10",
    "execute as @a[scores={dl_visited=20..}] at @s unless entity @s[tag=dl_ex20] run function douluo:gameplay/visit/m20",
    "execute as @a[scores={dl_visited=42..}] at @s unless entity @s[tag=dl_ex42] run function douluo:gameplay/visit/m42",
    "execute as @a[scores={dl_shalu_kills=100..}] at @s unless entity @s[tag=dl_hundred] run function douluo:gameplay/shalu/hundred",
    "execute as @a[scores={dl_mob_kills=10..}] at @s unless entity @s[tag=dl_k10] run function douluo:gameplay/milestones/k10",
    "execute as @a[scores={dl_mob_kills=50..}] at @s unless entity @s[tag=dl_k50] run function douluo:gameplay/milestones/k50",
    "execute as @a[scores={dl_mob_kills=200..}] at @s unless entity @s[tag=dl_k200] run function douluo:gameplay/milestones/k200",
    "function douluo:gameplay/wuhun/tick",
])

# ====================================================================== 首次进服
fj = [
    "scoreboard players set @s dl_joined 1",
    "scoreboard players set @s dl_power 1",
    "scoreboard players set @s dl_realm 0",
    "scoreboard players set @s dl_awakened 0",
    "scoreboard players set @s dl_rings 0",
    "scoreboard players set @s dl_cap 10",
    "scoreboard players set @s dl_exp 0",
    "scoreboard players set @s dl_exp_need 6",
    "scoreboard players set @s dl_wuhun 0",
    "scoreboard players set @s dl_direction 0",
    "scoreboard players set @s dl_shalu_kills 0",
    "scoreboard players set @s dl_visited 0",
    "scoreboard players set @s dl_rc 0",
    "scoreboard players set @s dl_tmp_q 0",
    "scoreboard players set @s dl_cd_meditate 0",
    "scoreboard players set @s dl_cd_hunt 0",
    "scoreboard players set @s dl_cd_possess 0",
    "scoreboard players set @s dl_cd_true 0",
    "scoreboard players set @s dl_cd_skill1 0",
    "scoreboard players set @s dl_cd_skill2 0",
    "scoreboard players set @s dl_cd_skill3 0",
    "scoreboard players set @s dl_cd_skill4 0",
    "scoreboard players set @s dl_cd_skill5 0",
    "scoreboard players set @s dl_cd_skill6 0",
    "scoreboard players set @s dl_cd_skill7 0",
    "scoreboard players set @s dl_cd_skill8 0",
    "scoreboard players set @s dl_cd_skill9 0",
    "scoreboard players set @s dl_cd_skill10 0",
    "scoreboard players set @s dl_possess_time 0",
    "scoreboard players set @s dl_zhen_time 0",
    "scoreboard players set @s dl_trigger 0",
    "scoreboard players set @s dl_mana_regen 0",
    "scoreboard players set @s dl_xtg 0",
    "scoreboard players set @s dl_tang_san_defeated 0",
    "scoreboard players operation @s dl_pvp_prev = @s dl_pvp_kills",
    "scoreboard players set @s dl_pvp_delta 0",
    "scoreboard players add #next_pid dl_tmp 1",
    "execute if score #next_pid dl_tmp matches 9.. run scoreboard players set #next_pid dl_tmp 1",
    "scoreboard players operation @s dl_pid = #next_pid dl_tmp",
]
for i in range(1, 9):
    fj.append(f"tag @s remove dl_slot_{i}")
for i in range(1, 9):
    fj.append(f"execute if score @s dl_pid matches {i} run tag @s add dl_slot_{i}")
fj += [
    "advancement grant @s only douluo:gameplay/first_join",
    "give @s ftbquests:book 1",
    give_item("@s", "awaken_stone", 1),
    "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.0",
    tell("@s", jtext("【斗罗大陆】欢迎来到圣魂村，你的魂师生涯由此开始。", "gold", True)),
    tell("@s", [jtext("① 右键 ", "gray"), jtext("任务书", "gold", True), jtext(" 打开（或按 L）；② 右键 ", "gray"), jtext("武魂觉醒石", "aqua"), jtext(" 选择方向并觉醒武魂。", "gray")]),
    tell("@s", [jtext("觉醒后按 ", "yellow"), jtext("C", "gold", True), jtext(" 打开魂师面板；按 ", "yellow"), jtext("G", "gold", True), jtext(" 一键召唤武魂/开启魂环；数字键 ", "yellow"), jtext("1~4", "gold", True), jtext(" 释放魂技，长按 ", "yellow"), jtext("R", "gold", True), jtext(" 呼出左侧魂技栏。", "gray")]),
    tell("@s", [jtext("遇到问题可点击 ", "gray"), {"text": "[玩法帮助]", "color": "yellow", "bold": True, "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 13"}, "hoverEvent": {"action": "show_text", "contents": "点击查看魂师玩法帮助"}}]),
    title("@s", "title", jtext("斗 罗 大 陆", "gold", True)),
    title("@s", "subtitle", jtext("圣魂村 · 武魂觉醒", "gray")),
    title("@s", "times", "10 60 20"),
]
fn("player/first_join", fj)

# v10 魂力（蓝条）：上限 = 20 + 魂力等级×2；每秒恢复 1 点；耗尽无法释放魂技
fn("mana/init", [
    "tag @s add dl_mana_init",
    "scoreboard players operation @s dl_mana_max = @s dl_power",
    "scoreboard players operation @s dl_mana_max *= #2 dl_const",
    "scoreboard players add @s dl_mana_max 20",
    "scoreboard players operation @s dl_mana = @s dl_mana_max",
    "scoreboard players set @s dl_mana_regen 0",
])
fn("mana/tick", [
    "scoreboard players operation @s dl_mana_max = @s dl_power",
    "scoreboard players operation @s dl_mana_max *= #2 dl_const",
    "scoreboard players add @s dl_mana_max 20",
    "execute if score @s dl_mana > @s dl_mana_max run scoreboard players operation @s dl_mana = @s dl_mana_max",
    "execute if score @s dl_mana matches ..-1 run scoreboard players set @s dl_mana 0",
    "execute unless score @s dl_mana < @s dl_mana_max run scoreboard players set @s dl_mana_regen 0",
    "execute if score @s dl_mana < @s dl_mana_max run scoreboard players add @s dl_mana_regen 1",
    "execute if score @s dl_mana_regen matches 10.. run scoreboard players add @s dl_mana 1",
    "execute if score @s dl_mana_regen matches 10.. run scoreboard players set @s dl_mana_regen 0",
    "execute if score @s dl_mana > @s dl_mana_max run scoreboard players operation @s dl_mana = @s dl_mana_max",
])

# ====================================================================== player/tick
pt = []
for cd in ["dl_cd_meditate", "dl_cd_hunt", "dl_cd_possess", "dl_cd_true", "dl_cd_skill1",
           "dl_cd_skill2", "dl_cd_skill3", "dl_cd_skill4", "dl_cd_skill5", "dl_cd_skill6",
           "dl_cd_skill7", "dl_cd_skill8", "dl_cd_skill9", "dl_cd_skill10"]:
    pt.append(f"execute if score @s {cd} matches 1.. run scoreboard players remove @s {cd} 1")
pt += [
    # v13：旧存档自动补全修为/等级上限，并按公式刷新所需修为
    "execute unless score @s dl_exp_need matches 1.. run function douluo:gameplay/train/refresh",
    "execute if score @s dl_power >= @s dl_cap run function douluo:gameplay/train/refresh",
    "execute if score @s dl_zhen_time matches 1 run function douluo:gameplay/zhen/end",
    "execute if score @s dl_zhen_time matches 1.. run scoreboard players remove @s dl_zhen_time 1",
    "scoreboard players operation @s dl_pvp_delta = @s dl_pvp_kills",
    "scoreboard players operation @s dl_pvp_delta -= @s dl_pvp_prev",
    "scoreboard players operation @s dl_pvp_prev = @s dl_pvp_kills",
    "execute if score @s dl_pvp_delta matches 1.. if dimension douluo:slaughter_city run scoreboard players add @s dl_shalu_kills 1",
    "execute if score @s dl_pvp_delta matches 1.. if biome ~ ~ ~ douluo:tiandou_arena run scoreboard players add @s dl_shalu_kills 1",
    # 潜行标志：潜行时长统计每刻 +1 表示正在潜行；结果供 items/rc_badge、items/rc_mark 使用
    "scoreboard players operation @s dl_crouch_delta = @s dl_crouch",
    "scoreboard players operation @s dl_crouch_delta -= @s dl_crouch_prev",
    "scoreboard players operation @s dl_crouch_prev = @s dl_crouch",
    "scoreboard players set @s dl_sneak_flag 0",
    "execute if score @s dl_crouch_delta matches 1.. run scoreboard players set @s dl_sneak_flag 1",
    # v10：玄天功标记镜像供客户端 HUD/面板读取
    "execute if entity @s[tag=dl_xuantian] run scoreboard players set @s dl_xtg 1",
    "execute unless entity @s[tag=dl_xuantian] run scoreboard players set @s dl_xtg 0",
    # v10：魂力蓝条初始化、上限与恢复（旧存档玩家首次进入自动补全）
    "execute unless entity @s[tag=dl_mana_init] run function douluo:gameplay/mana/init",
    "execute if entity @s[tag=dl_mana_init] run function douluo:gameplay/mana/tick",
]
fn("player/tick", pt)

# ====================================================================== 触发菜单
tr = []
for v in range(1, 6):
    tr.append(f"execute if entity @s[tag=dl_choosing] if score @s dl_trigger matches {v} run function douluo:gameplay/awaken/choose_{v}")
tr += [
    "execute if score @s dl_trigger matches 10 run function douluo:gameplay/panel/use",
    "execute if score @s dl_trigger matches 11 run function douluo:gameplay/items/give_book",
    "execute if score @s dl_trigger matches 12 run function douluo:gameplay/items/give_awaken",
    "execute if score @s dl_trigger matches 13 run function douluo:gameplay/help",
    # v10：游戏内魂师面板调用（30=修炼，41~44=第一至第四魂技）
    "execute if score @s dl_trigger matches 30 run function douluo:gameplay/meditate/use",
    "execute if score @s dl_trigger matches 31 run function douluo:gameplay/wuhun/toggle",
    "execute if score @s dl_trigger matches 41 run function douluo:gameplay/skills/cast_1",
    "execute if score @s dl_trigger matches 42 run function douluo:gameplay/skills/cast_2",
    "execute if score @s dl_trigger matches 43 run function douluo:gameplay/skills/cast_3",
    "execute if score @s dl_trigger matches 44 run function douluo:gameplay/skills/cast_4",
    "execute if score @s dl_trigger matches 45 run function douluo:gameplay/skills/cast_5",
    "execute if score @s dl_trigger matches 46 run function douluo:gameplay/skills/cast_6",
    "execute if score @s dl_trigger matches 47 run function douluo:gameplay/skills/cast_7",
    "execute if score @s dl_trigger matches 48 run function douluo:gameplay/skills/cast_8",
    "execute if score @s dl_trigger matches 49 run function douluo:gameplay/skills/cast_9",
    "execute if score @s dl_trigger matches 50 run function douluo:gameplay/skills/cast_10",
    "scoreboard players set @s dl_trigger 0",
]
fn("player/trigger", tr)

fn("help", [
    tell("@s", jtext("===== 斗罗大陆 · 魂师玩法 =====", "gold", True)),
    tell("@s", jtext("① 武魂觉醒：右键「武魂觉醒石」，点击聊天栏方向后随机获得 16 武魂之一。", "white")),
    tell("@s", jtext("② 修炼魂力：按 C 打开魂师面板点击「修炼」，或右键「魂师徽章」冥想；普通每次 +1 修为（冷却 4 秒），习得玄天功后每次 +5 修为（冷却 2 秒）。", "white")),
    tell("@s", jtext("③ 等级上限：每 10 级必须吸收下一魂环才能突破（10/20/…/90 级分别需第 1~9 魂环），到上限后修为不再累积；升级所需修为随等级和十级段递增。", "yellow")),
    tell("@s", jtext("④ 猎取魂环：在星斗大森林/猎魂森林/极北之地/主世界野外会自然生成带 S 级精模的魂兽；也可在指定地点用猎魂令召唤或与剧情 NPC 对话。击杀魂兽掉落魂环。", "white")),
    tell("@s", jtext("⑤ 吸收魂环：右键魂环，需魂力≥下一环位×10；每次只吸收 1 枚并占据下一个魂环位；第 1~9 魂环依次解锁第 1~9 魂技，九环圆满后自动解锁第 10 魂技（神技）。", "white")),
    tell("@s", jtext("⑥ 武魂召唤：按 G 一键召唤/收回武魂并开启魂环。六翼天使、蓝电霸王龙、邪火凤凰、白虎、蓝银皇、七宝琉璃塔等非器武魂为「变身」：角色直接化作对应金色/S 级武魂真身（第一人称不会遮挡视野），再按 G 收回；昊天锤、七杀剑为「手持武魂」：按 G 直接凝于主手，左键近战，再按 G 收回原物品。旧的「武魂印记」已取消。", "white")),
    tell("@s", jtext("⑦ 魂技：数字键 1~4 直接释放；5~10 长按 R 呼出屏幕左侧 10 格魂技侧边栏，滚轮选择后松开 R 释放（第 10 魂技需九环圆满）。每个魂技都有独立特效、冷却与蓝耗，魂力不足无法施展。", "white")),
    tell("@s", jtext("⑧ 魂技破坏：魂技只在主世界野外可破坏地形；城内区域、Boss 挑战维度与杀戮之都禁止破坏方块。", "gold")),
    tell("@s", jtext("⑨ 物品用法：请对空气或地面右键使用物品（不要对着箱子/门等可交互方块）。", "yellow")),
    tell("@s", jtext("⑩ 常用指令：/function douluo:help 地标传送；/function douluo:shalu/help 杀戮之都；/trigger dl_trigger set 14 查看常驻 NPC 列表；/function douluo:tp/xingdou_lake 直达中心湖。", "gray")),
    tell("@s", [
        {"text": "[打开魂师面板] ", "color": "aqua", "bold": True, "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 10"}, "hoverEvent": {"action": "show_text", "contents": "查看境界、魂环与魂技"}},
        {"text": "[补领任务书] ", "color": "gold", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 11"}, "hoverEvent": {"action": "show_text", "contents": "补发一本 FTB 任务书"}},
        {"text": "[补领觉醒石]", "color": "light_purple", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 12"}, "hoverEvent": {"action": "show_text", "contents": "尚未觉醒时可补发觉醒石"}},
    ]),
])

# ====================================================================== 右键分发
rc = [
    "scoreboard players set #cmd dl_tmp 0",
    "execute store result score #cmd dl_tmp run data get entity @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1] Item.tag.CustomModelData",
    "scoreboard players set @s dl_rc 0",
    "execute if score #cmd dl_tmp matches 1001..1016 run function douluo:gameplay/items/rc_mark",
    "execute if score #cmd dl_tmp matches 2101..2105 run function douluo:gameplay/items/rc_ring",
    "execute if score #cmd dl_tmp matches 2201..2203 run function douluo:gameplay/items/rc_keep",
    "execute if score #cmd dl_tmp matches 2210 run function douluo:gameplay/items/rc_awaken",
    "execute if score #cmd dl_tmp matches 2211 run function douluo:gameplay/items/rc_badge",
    "execute if score #cmd dl_tmp matches 2212 run function douluo:gameplay/items/rc_hunt",
    "execute if score #cmd dl_tmp matches 2213 run function douluo:gameplay/items/rc_storage",
    "execute if score #cmd dl_tmp matches 2214 run function douluo:gameplay/items/rc_power",
    "execute if score #cmd dl_tmp matches 2215 run function douluo:gameplay/items/rc_heal",
    "execute if score #cmd dl_tmp matches 2216 run function douluo:gameplay/items/rc_antidote",
    "execute if score #cmd dl_tmp matches 2217..2218 run function douluo:gameplay/items/rc_keep",
    "execute if score #cmd dl_tmp matches 2219 run function douluo:gameplay/items/rc_bolt",
    "execute if score #cmd dl_tmp matches 2220 run function douluo:gameplay/items/rc_herb",
    "execute if score #cmd dl_tmp matches 3001..3010 run function douluo:gameplay/items/rc_skill",
]
fn("items/right_click", rc)

KILL_NEAR = "kill @e[type=minecraft:snowball,distance=..5,sort=nearest,limit=1]"

# 武魂印记
refund_mark = [f"execute if score #cmd dl_tmp matches {MARK_CMD_BASE + i} run function douluo:gameplay/items/refund/mark_{i}" for i in range(1, 17)]
fn("items/refund/mark_refund", refund_mark)
fn("items/rc_mark", [
    tell("@s", jtext("旧的「武魂印记」已取消：现在直接按 G 键即可一键召唤/收回武魂并开启魂环（器武魂凝于手中，其余武魂直接变身）。", "yellow")),
])

# 魂环
fn("items/rc_ring", [
    KILL_NEAR,
    "execute if score #cmd dl_tmp matches 2101 run function douluo:gameplay/items/refund/ring_1",
    "execute if score #cmd dl_tmp matches 2102 run function douluo:gameplay/items/refund/ring_2",
    "execute if score #cmd dl_tmp matches 2103 run function douluo:gameplay/items/refund/ring_3",
    "execute if score #cmd dl_tmp matches 2104 run function douluo:gameplay/items/refund/ring_4",
    "execute if score #cmd dl_tmp matches 2105 run function douluo:gameplay/items/refund/ring_5",
    "execute if score #cmd dl_tmp matches 2101 run function douluo:gameplay/ring/use_1",
    "execute if score #cmd dl_tmp matches 2102 run function douluo:gameplay/ring/use_2",
    "execute if score #cmd dl_tmp matches 2103 run function douluo:gameplay/ring/use_3",
    "execute if score #cmd dl_tmp matches 2104 run function douluo:gameplay/ring/use_4",
    "execute if score #cmd dl_tmp matches 2105 run function douluo:gameplay/ring/use_5",
])

# 保留类物品（魂币/结晶/骨片）：右键不消耗，原样退回
keep_refund = []
for cmd, key in sorted(COMMON_BY_CMD.items()):
    if key in ("coin_gold", "coin_silver", "coin_copper", "ring_crystal", "bone_shard"):
        keep_refund.append(f"execute if score #cmd dl_tmp matches {cmd} run function douluo:gameplay/items/refund/common_{key}")
fn("items/rc_keep", [KILL_NEAR] + keep_refund)

# 觉醒石
fn("items/rc_awaken", [
    KILL_NEAR,
    "function douluo:gameplay/awaken/start",
])
# 徽章
fn("items/rc_badge", [
    KILL_NEAR,
    "function douluo:gameplay/items/refund/common_badge",
    "execute if score @s dl_sneak_flag matches 1 run function douluo:gameplay/panel/use",
    "execute unless score @s dl_sneak_flag matches 1 run function douluo:gameplay/meditate/use",
])
# 猎魂令
fn("items/rc_hunt", [
    KILL_NEAR,
    "function douluo:gameplay/items/refund/common_hunt_token",
    "function douluo:gameplay/hunt/use_token",
])
# 消耗品
fn("items/rc_storage", [KILL_NEAR, "function douluo:gameplay/items/use_storage_ring"])
fn("items/rc_power", [
    KILL_NEAR,
    "execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/common_power_potion",
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法炼化魂力药剂。", "red")),
    "execute if score @s dl_awakened matches 1 run function douluo:gameplay/items/use_power_potion",
])
fn("items/rc_heal", [KILL_NEAR, "function douluo:gameplay/items/use_heal_potion"])
fn("items/rc_antidote", [KILL_NEAR, "function douluo:gameplay/items/use_antidote"])
fn("items/rc_bolt", [KILL_NEAR, "function douluo:gameplay/items/use_tangmen_bolt"])
fn("items/rc_herb", [
    KILL_NEAR,
    "execute unless score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/common_fairy_herb",
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法炼化仙草。", "red")),
    "execute if score @s dl_awakened matches 1 if score @s dl_power matches 99.. run function douluo:gameplay/items/refund/common_fairy_herb",
    "execute if score @s dl_awakened matches 1 if score @s dl_power matches 99.. run " + tell("@s", jtext("魂力已达 99 级极限，仙草药力无处可纳。", "gold")),
    "execute if score @s dl_awakened matches 1 if score @s dl_power matches ..98 run function douluo:gameplay/items/use_fairy_herb",
])

# 魂技令牌
fn("items/refund/skill_refund", [
    f"execute if score #cmd dl_tmp matches {SKILL_TOKEN_CMD[slot]} run function douluo:gameplay/items/refund/skill_{slot}"
    for slot in range(1, 11)
])
for slot in range(1, 11):
    fn(f"items/refund/skill_{slot}", [
        f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/items/refund/skill_{i}_{slot}" for i in range(1, 17)
    ])
fn("items/rc_skill", [
    KILL_NEAR,
    "function douluo:gameplay/items/refund/skill_refund",
] + [
    f"execute if score #cmd dl_tmp matches {SKILL_TOKEN_CMD[slot]} run function douluo:gameplay/skills/cast_{slot}"
    for slot in range(1, 11)
])

# ====================================================================== 武魂觉醒
fn("awaken/start", [
    "execute if score @s dl_awakened matches 1 run function douluo:gameplay/items/refund/common_awaken_stone",
    "execute if score @s dl_awakened matches 1 run " + tell("@s", jtext("你已经觉醒武魂。武魂终生不可更改。", "yellow")),
    "execute if score @s dl_awakened matches 1 run function douluo:gameplay/panel/use",
    "execute unless score @s dl_awakened matches 1 run tag @s add dl_choosing",
    "execute unless score @s dl_awakened matches 1 run function douluo:gameplay/awaken/menu",
])
menu = [
    tell("@s", jtext("========== 武魂觉醒 ==========", "gold", True)),
    tell("@s", jtext("请选择你的武魂方向（点击下方选项，选定后在该方向武魂池随机觉醒）：", "white")),
]
for d, (dname, color, desc) in DIRECTIONS.items():
    menu.append(tell("@s", [
        {"text": f"[{dname}] ", "color": color, "bold": True, "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {d}"}, "hoverEvent": {"action": "show_text", "contents": f"{dname}：{desc}"}},
        jtext(desc, "gray"),
    ]))
menu.append(tell("@s", jtext("提示：方向决定武魂池，具体武魂随机；觉醒后不可更改。", "dark_gray")))
fn("awaken/menu", menu)

for d, (dname, color, desc) in DIRECTIONS.items():
    pool = DIRECTION_POOL[d]
    lines = [
        "tag @s remove dl_choosing",
        f"scoreboard players set @s dl_direction {d}",
        tell("@s", jtext(f"你选择了「{dname}」——{desc}", color, True)),
    ]
    if len(pool) == 1:
        lines.append("function douluo:gameplay/awaken/grant_15")
    else:
        lines += [
            "execute store result score #r dl_tmp run time query gametime",
            "scoreboard players operation #r dl_tmp += @s dl_pid",
            "scoreboard players operation #r dl_tmp *= #97 dl_const",
            f"scoreboard players operation #r dl_tmp %= #{len(pool)} dl_const",
        ]
        for idx, wid in enumerate(pool):
            lines.append(f"execute if score #r dl_tmp matches {idx} run function douluo:gameplay/awaken/grant_{wid}")
    fn(f"awaken/choose_{d}", lines)

for id_, w in WUHUN_BY_ID.items():
    dname, dcolor, _ = DIRECTIONS[w["dir"]]
    lines = [
        f"scoreboard players set @s dl_wuhun {id_}",
        "scoreboard players set @s dl_awakened 1",
        "execute if score @s dl_power matches ..0 run scoreboard players set @s dl_power 1",
        "advancement grant @s only douluo:gameplay/awakened",
        badge_item(),
        give_item("@s", "power_potion", 2),
        give_item("@s", "hunt_token", 1),
        "playsound douluo:ring_absorb master @s ~ ~ ~ 0.8 1.2",
        "particle minecraft:totem_of_undying ~ ~1 ~ 1.5 1.5 1.5 0.2 80",
        "particle minecraft:end_rod ~ ~1 ~ 1 1.5 1 0.1 30",
        tell("@s", jtext(f"◈ 本命武魂：{w['name']}（{dname}）", "gold", True)),
        tell("@s", jtext(w["desc"], "white")),
        tell("@s", jtext("已发放：魂师徽章、魂力药剂×2、猎魂令×1。按 G 一键召唤武魂/开启魂环，按 C 打开魂师面板点击「修炼」即可开始修炼！", "aqua")),
        tell("@s", jtext("【如何开启魂环】前往星斗大森林/猎魂森林/落日森林/极北之地或主世界野外猎杀魂兽，击杀后拾取魂环并右键吸收；每 10 级需吸收一枚新魂环才能继续突破等级上限。", "yellow")),
        title("@s", "title", jtext(w["name"], "gold", True)),
        title("@s", "subtitle", jtext(f"武魂觉醒 · {dname}", dcolor)),
        title("@s", "times", "10 50 15"),
    ]
    fn(f"awaken/grant_{id_}", lines)

# ====================================================================== 修炼 / 等级
fn("meditate/use", [
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，请先右键使用武魂觉醒石。", "red")),
    "execute if score @s dl_awakened matches 1 if score @s dl_cd_meditate matches 1.. run " + title("@s", "actionbar", jtext("气息尚未平复，稍后再修炼……", "gray")),
    "execute if score @s dl_awakened matches 1 if score @s dl_cd_meditate matches ..0 run function douluo:gameplay/meditate/do",
])
# v13 修为 / 等级上限体系：
# 1) 每一级不再直接加“等级”，而是累积修为；升级所需修为 = 5 + 等级 + 8×(等级÷10)，每十级门槛逐级抬高；
# 2) 等级上限 = min(99, (魂环数+1)×10)：10 级需第一魂环、20 级需第二魂环……90 级需第九魂环；
# 3) 普通修炼 +1 修为（冷却 4 秒）；玄天功 +5 修为（冷却 2 秒）。
fn("train/refresh", [
    # 等级上限
    "scoreboard players operation @s dl_cap = @s dl_rings",
    "scoreboard players add @s dl_cap 1",
    "scoreboard players operation @s dl_cap *= #10 dl_const",
    "execute if score @s dl_cap matches 100.. run scoreboard players set @s dl_cap 99",
    # 下一级所需修为
    "scoreboard players operation @s dl_exp_need = @s dl_power",
    "scoreboard players operation #tier dl_tmp = @s dl_power",
    "scoreboard players operation #tier dl_tmp /= #10 dl_const",
    "scoreboard players operation #tier dl_tmp *= #8 dl_const",
    "scoreboard players operation @s dl_exp_need += #tier dl_tmp",
    "scoreboard players add @s dl_exp_need 5",
    # 到达上限后清空溢出修为
    "execute if score @s dl_power >= @s dl_cap run scoreboard players set @s dl_exp 0",
])
fn("train/resolve", [
    "execute if score @s dl_power < @s dl_cap if score @s dl_exp >= @s dl_exp_need run function douluo:gameplay/train/levelup",
    "execute if score @s dl_power >= @s dl_cap run scoreboard players set @s dl_exp 0",
])
fn("train/levelup", [
    "scoreboard players add @s dl_power 1",
    "scoreboard players operation @s dl_exp -= @s dl_exp_need",
    "function douluo:gameplay/level/check",
    "execute if score @s dl_power < @s dl_cap if score @s dl_exp >= @s dl_exp_need run function douluo:gameplay/train/levelup",
])
for _amt in (1, 5, 10, 30, 60):
    fn(f"train/gain_{_amt}", [f"scoreboard players set #gain dl_tmp2 {_amt}", "function douluo:gameplay/train/gain"])
fn("train/gain", [
    "function douluo:gameplay/train/refresh",
    "tag @s remove dl_gain_ok",
    "execute if score @s dl_power < @s dl_cap run tag @s add dl_gain_ok",
    "execute if entity @s[tag=dl_gain_ok] run scoreboard players operation @s dl_exp += #gain dl_tmp2",
    "execute if entity @s[tag=dl_gain_ok] run function douluo:gameplay/train/resolve",
    "tag @s remove dl_gain_ok",
])
fn("meditate/do", [
    "tag @s remove dl_cult_ok",
    "function douluo:gameplay/train/refresh",
    "execute if score @s dl_power < @s dl_cap run tag @s add dl_cult_ok",
    "execute unless entity @s[tag=dl_cult_ok] if score @s dl_rings matches 9 run " + tell("@s", jtext("你的魂力已达 99 级极限，无需再修炼。", "gold")),
    "execute unless entity @s[tag=dl_cult_ok] unless score @s dl_rings matches 9 run " + tell("@s", [jtext("已达当前等级上限 Lv.", "gold"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext(" / ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"}, jtext("，请吸收下一魂环突破上限！", "gold")]),
    "execute if entity @s[tag=dl_cult_ok] run scoreboard players set @s dl_cd_meditate 80",
    "execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run scoreboard players set @s dl_cd_meditate 40",
    "execute if entity @s[tag=dl_cult_ok] unless entity @s[tag=dl_xuantian] run scoreboard players set #gain dl_tmp2 3",
    "execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run scoreboard players set #gain dl_tmp2 15",
    "execute if entity @s[tag=dl_cult_ok] run function douluo:gameplay/train/gain",
    "execute if entity @s[tag=dl_cult_ok] run advancement grant @s only douluo:gameplay/meditate_first",
    "execute if entity @s[tag=dl_cult_ok] run playsound minecraft:block.beacon.power_select player @s ~ ~ ~ 0.5 1.5",
    "execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run playsound douluo:true_body player @s ~ ~ ~ 0.25 1.55",
    "execute if entity @s[tag=dl_cult_ok] run particle minecraft:enchant ~ ~1 ~ 0.6 0.8 0.6 0.6 20",
    "execute if entity @s[tag=dl_cult_ok] run function douluo:gameplay/level/check",
    "execute if entity @s[tag=dl_cult_ok] unless entity @s[tag=dl_xuantian] run " + tell("@s", [jtext("盘膝修炼：修为 +3  →  Lv.", "aqua"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext("  修为 ", "gray"), {"score": {"name": "@s", "objective": "dl_exp"}, "color": "green"}, jtext("/", "gray"), {"score": {"name": "@s", "objective": "dl_exp_need"}, "color": "green"}, jtext("  上限 ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"}]),
    "execute if entity @s[tag=dl_cult_ok] if entity @s[tag=dl_xuantian] run " + tell("@s", [jtext("玄天功运转：修为 +15  →  Lv.", "light_purple"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext("  修为 ", "gray"), {"score": {"name": "@s", "objective": "dl_exp"}, "color": "green"}, jtext("/", "gray"), {"score": {"name": "@s", "objective": "dl_exp_need"}, "color": "green"}, jtext("  上限 ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"}]),
    "tag @s remove dl_cult_ok",
])

lc = [
    "function douluo:gameplay/train/refresh",
    "scoreboard players operation #old_realm dl_tmp = @s dl_realm",
    "scoreboard players operation @s dl_realm = @s dl_power",
    "scoreboard players operation @s dl_realm /= #10 dl_const",
    "execute if score @s dl_realm > #old_realm dl_tmp run function douluo:gameplay/level/realm_up",
]
for lv in [10, 20, 30, 40, 50, 60, 70, 80, 90]:
    lc.append(f"execute if score @s dl_power matches {lv}.. run advancement grant @s only douluo:gameplay/level_{lv}")
lc.append("execute if score @s dl_power matches 99.. run advancement grant @s only douluo:gameplay/level_99")
fn("level/check", lc)

realm_names = ["魂士", "魂师", "大魂师", "魂尊", "魂宗", "魂王", "魂帝", "魂圣", "魂斗罗", "封号斗罗"]
realm_up = ["playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.0"]
for i, rn in enumerate(realm_names):
    if i == 0:
        continue
    realm_up.append(f"execute if score @s dl_realm matches {i} run " + tell("@s", jtext(f"★ 境界突破 · {rn}！", "gold", True)))
    realm_up.append(f"execute if score @s dl_realm matches {i} run " + title("@s", "subtitle", jtext(f"境界突破 · {rn}", "gold")))
realm_up += ["execute if score @s dl_realm matches 1.. run " + title("@s", "title", jtext("突 破", "gold", True)),
             "title @s times 8 40 15"]
fn("level/realm_up", realm_up)

# ====================================================================== 魂师面板
fn("panel/use", [
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂。右键武魂觉醒石开始觉醒。", "yellow")),
    "execute if score @s dl_awakened matches 1 run function douluo:gameplay/panel/dispatch",
])
fn("panel/dispatch", [f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/panel/w{i}" for i in range(1, 17)])

for id_, w in WUHUN_BY_ID.items():
    dname, dcolor, _ = DIRECTIONS[w["dir"]]
    lines = [
        tell("@s", jtext(f"===== 魂师面板 · {w['name']} =====", "gold", True)),
        tell("@s", [jtext("武魂：", "gray"), jtext(w["name"], "gold", True), jtext(f" ｜ {dname} ｜ {w['desc']}", "white")]),
        tell("@s", [
            jtext(" ｜ 等级上限 ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"},
            jtext("（修为 ", "gray"), {"score": {"name": "@s", "objective": "dl_exp"}, "color": "green"},
            jtext("/", "gray"), {"score": {"name": "@s", "objective": "dl_exp_need"}, "color": "green"}, jtext("） ｜ 魂环：", "gray"), {"score": {"name": "@s", "objective": "dl_rings"}, "color": "light_purple"},
            jtext(" / 9 ｜ 杀敌：", "gray"), {"score": {"name": "@s", "objective": "dl_mob_kills"}, "color": "yellow"},
        ]),
    ]
    for chunk in (range(1, 6), range(6, 11)):
        skills_line = [jtext("魂技：", "gray")]
        for slot in chunk:
            skills_line.append(jtext(f"{slot}.{w['skills'][slot - 1]}  ", dcolor))
        lines.append(tell("@s", skills_line))
    lines += [
        tell("@s", [
            {"text": "[补领任务书] ", "color": "gold", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 11"}, "hoverEvent": {"action": "show_text", "contents": "补发 FTB 任务书"}},
            {"text": "[玩法帮助]", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/trigger dl_trigger set 13"}, "hoverEvent": {"action": "show_text", "contents": "查看玩法说明"}},
        ]),
    ]
    fn(f"panel/w{id_}", lines)

# ====================================================================== 魂环被动
fn("ring/passive_tick", [
    "effect give @a[scores={dl_rings=1..2}] minecraft:health_boost 4 0 true",
    "effect give @a[scores={dl_rings=3..4}] minecraft:health_boost 4 1 true",
    "effect give @a[scores={dl_rings=5..6}] minecraft:health_boost 4 2 true",
    "effect give @a[scores={dl_rings=7..8}] minecraft:health_boost 4 3 true",
    "effect give @a[scores={dl_rings=9}] minecraft:health_boost 4 4 true",
])

# ====================================================================== 魂环掉落与吸收
for tier, cname, color, cmd in RING_TIERS:
    rname = f"{cname}魂环"
    rcolor = {1: "white", 2: "yellow", 3: "light_purple", 4: "dark_purple", 5: "red"}[tier]
    name_j = js(jtext(rname, rcolor, True))
    lore1 = js(jtext("右键吸收 · 自动占据下一魂环位", "gray"))
    lore2 = js(jtext("需魂力达到：下一环位 × 10", "gray"))
    ring_tag = "{CustomModelData:" + cmd + ",display:{Name:'" + name_j + "',Lore:['" + lore1 + "','" + lore2 + "']}}"
    crystal_tag = "{CustomModelData:2217,display:{Name:'" + js(jtext("魂环结晶", "aqua")) + "',Lore:['" + js(jtext("魂环凝聚而成的珍贵材料", "gray")) + "']}}"
    loot = {
        "type": "minecraft:entity",
        "pools": [
            {"rolls": 1.0, "entries": [{"type": "minecraft:item", "name": "minecraft:snowball",
                                         "functions": [{"function": "minecraft:set_nbt", "tag": ring_tag}]}]},
            {"rolls": 1.0, "conditions": [{"condition": "minecraft:random_chance", "chance": 0.35}],
             "entries": [{"type": "minecraft:item", "name": "minecraft:snowball", "functions": [
                 {"function": "minecraft:set_nbt", "tag": crystal_tag}]}]},
        ],
    }
    write(f"data/douluo/loot_tables/entities/soulbeast_tier{tier}.json", js(loot) + "\n")

    fn(f"ring/use_{tier}", [
        f"scoreboard players set @s dl_tmp_q {tier}",
        "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法吸收魂环。", "red")),
        "execute if score @s dl_awakened matches 1 if score @s dl_rings matches 9.. run " + tell("@s", jtext("你的九个魂环位已满，无法继续吸收。", "gold")),
        "execute if score @s dl_awakened matches 1 unless score @s dl_rings matches 9.. run function douluo:gameplay/ring/check",
    ])

fn("ring/check", [
    "scoreboard players operation #need dl_tmp = @s dl_rings",
    "scoreboard players add #need dl_tmp 1",
    "scoreboard players operation #need dl_tmp *= #10 dl_const",
    "execute if score @s dl_power < #need dl_tmp run function douluo:gameplay/ring/too_low",
    "execute if score @s dl_power >= #need dl_tmp run function douluo:gameplay/ring/absorb_ok",
])
fn("ring/too_low", [
    tell("@s", [jtext("魂力不足！吸收下一魂环需要魂力 ", "red"), {"score": {"name": "#need", "objective": "dl_tmp"}, "color": "yellow"}, jtext("（当前 ", "gray"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "aqua"}, jtext("）", "gray")]),
    "playsound minecraft:block.note_block.bass master @s ~ ~ ~ 0.7 0.7",
])
absorb_ok = []
for tier, _, _, cmd in RING_TIERS:
    absorb_ok.append(f"execute if score @s dl_tmp_q matches {tier} run clear @s minecraft:snowball{{CustomModelData:{cmd}}} 1")
# v13 修复：先把本次吸收的魂环位锁进 #slot dl_tmp，再按固定槽位分派；
# fill_N 用 set 幂等赋值，彻底避免旧版 add 1 导致 0→9 环连锁触发
absorb_ok += [
    "scoreboard players operation #slot dl_tmp = @s dl_rings",
    "scoreboard players add #slot dl_tmp 1",
]
for slot in range(1, 10):
    absorb_ok.append(f"execute if score #slot dl_tmp matches {slot} run function douluo:gameplay/ring/fill_{slot}")
fn("ring/absorb_ok", absorb_ok)

for slot in range(1, 10):
    lines = [
        f"scoreboard players operation @s dl_ring{slot} = @s dl_tmp_q",
        f"scoreboard players set @s dl_rings {slot}",
        "scoreboard players set @s dl_exp 0",
        "function douluo:gameplay/train/refresh",
        f"advancement grant @s only douluo:gameplay/ring_{slot}",
    ]
    if slot <= 4:
        lines.append("function douluo:gameplay/skills/unlock")
    lines.append("function douluo:gameplay/ring/announced")
    fn(f"ring/fill_{slot}", lines)

fn("ring/announced", [
    "scoreboard players set @s dl_tmp_q 0",
    "playsound douluo:ring_absorb master @a ~ ~ ~ 1.0 1.0",
    "particle minecraft:end_rod ~ ~1 ~ 1.6 2.0 1.6 0.08 90",
    "particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.5 1.2 0.2 60",
    tell("@s", [jtext("◈ 魂环吸收成功！当前魂环数：", "light_purple", True), {"score": {"name": "@s", "objective": "dl_rings"}, "color": "gold"}, jtext(" / 9", "gray")]),
    title("@s", "title", jtext("魂环吸收", "light_purple", True)),
    title("@s", "subtitle", jtext("魂力奔涌，实力暴涨", "gray")),
    title("@s", "times", "8 40 15"),
])

fn("skills/unlock", [f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/skills/unlock_w{i}" for i in range(1, 17)])
for id_, w in WUHUN_BY_ID.items():
    unlock_lines = []
    for slot in range(1, 11):
        need = 9 if slot == 10 else slot
        unlock_lines.append(
            f"execute if score @s dl_rings matches {need}.. run function douluo:gameplay/items/skill/give_{id_}_{slot}")
    fn(f"skills/unlock_w{id_}", unlock_lines)

# ====================================================================== 猎魂
hunt_ok_biomes = ["douluo:hunt_soul_forest", "douluo:xingdou_forest", "douluo:luori_forest",
                  "douluo:royal_hunt", "douluo:jibei"]
fn("hunt/use_token", [
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法使用猎魂令。", "red")),
    "execute if score @s dl_awakened matches 1 if score @s dl_cd_hunt matches 1.. run " + title("@s", "actionbar", jtext("猎魂令气息未散，稍后再用。", "gray")),
    "execute if score @s dl_awakened matches 1 if score @s dl_cd_hunt matches ..0 run function douluo:gameplay/hunt/locate",
])
loc = []
for b in hunt_ok_biomes:
    loc.append(f"execute unless entity @s[tag=dl_hunt_ok] if biome ~ ~ ~ {b} run tag @s add dl_hunt_ok")
loc += [
    "execute if entity @s[tag=dl_hunt_ok] run function douluo:gameplay/hunt/do",
    "execute unless entity @s[tag=dl_hunt_ok] run " + tell("@s", jtext("此处没有魂兽踪迹。请前往猎魂森林、星斗大森林、落日森林、皇家狩猎场或极北之地，对空气/地面右键使用猎魂令。", "red")),
    "tag @s remove dl_hunt_ok",
]
fn("hunt/locate", loc)

fn("hunt/do", [
    "clear @s minecraft:snowball{CustomModelData:2212} 1",
    "scoreboard players set @s dl_cd_hunt 100",
    "playsound douluo:boss_roar_ape master @a ~ ~ ~ 0.45 1.35",
    tell("@s", jtext("猎魂令碎裂，魂兽气息逼近！击杀它们获取魂环。", "green")),
    "execute if score @s dl_power matches 70.. run function douluo:gameplay/hunt/tier5",
    "execute if score @s dl_power matches 50..69 run function douluo:gameplay/hunt/tier4",
    "execute if score @s dl_power matches 30..49 run function douluo:gameplay/hunt/tier3",
    "execute if score @s dl_power matches 20..29 run function douluo:gameplay/hunt/tier2",
    "execute if score @s dl_power matches ..19 run function douluo:gameplay/hunt/tier1",
])


def mob_summon(mob, dx, dz, name, color, hp, atk, tier, extra=""):
    nbt = ("{Attributes:[{Name:\"minecraft:generic.max_health\",Base:" + f"{hp}.0d" + "},{Name:\"minecraft:generic.attack_damage\",Base:" + f"{atk}.0d" + "}],"
           f"Health:{hp}.0f,CustomName:'" + js(jtext(name, color, True)) + "',CustomNameVisible:1b,"
           "PersistenceRequired:1b,Tags:[\"dl_soulbeast\"],"
           f"DeathLootTable:\"douluo:entities/soulbeast_tier{tier}\"" + (("," + extra) if extra else "") + "}")
    return f"execute at @s positioned ~{dx} ~ ~{dz} run summon minecraft:{mob} ~ ~ ~ {nbt}"


# v13：猎魂令改为调用模组指令生成带 S 级 3D 精模的魂兽实体（不再是原版生物换名）
hunt_specs = {
    1: ["mandala_snake", "man_face_spider", "ghost_wolf"],
    2: ["phoenix_tail_snake", "earth_bear", "ice_snow_fox"],
    3: ["amethyst_wing_lion", "gale_wolf", "icefield_scorpion", "purple_thunder_eagle"],
    4: ["dark_gold_bear", "crypt_spider_empress", "polar_snow_ape", "soul_eater_flower"],
    5: ["golden_crocodile_king", "xuanbing_snake_emperor"],
}
for tier, species in hunt_specs.items():
    lines = []
    for i, key in enumerate(species):
        ang = (i * 2 * math.pi / max(1, len(species))) if len(species) > 1 else 0
        dx = round(math.cos(ang) * 2.8, 2)
        dz = round(math.sin(ang) * 2.8, 2)
        lines.append(f"execute at @s positioned ~{dx} ~ ~{dz} run douluo_beast spawn {key}")
    lines.append("execute at @s run effect give @e[type=!minecraft:player,tag=dl_soulbeast,distance=..12] minecraft:glowing 60 0 true")
    fn(f"hunt/tier{tier}", lines)

# ====================================================================== 武魂召唤（v15：G 键变身 / 手持武魂）
RP_ITEM_MODELS = HERE.parent / "resourcepack" / "Douluo_Gameplay" / "assets" / "douluo" / "models" / "item"


def _model_bounds(model_name):
    """读取 S 级武魂模型原始包围盒（单位：像素 0..16），用于脚底对齐与真实体积缩放。"""
    try:
        data = json.loads((RP_ITEM_MODELS / (model_name + ".json")).read_text(encoding="utf-8"))
        xs, ys, zs = [], [], []
        for e in data.get("elements", []):
            f, t = e["from"], e["to"]
            xs += [f[0], t[0]]; ys += [f[1], t[1]]; zs += [f[2], t[2]]
        return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)
    except Exception:
        return 0.0, 16.0, 0.0, 16.0, 0.0, 16.0


def item_display_cmd(cmd, scale, tags, translation=(0.0, 0.0, 0.0), view_range=5.0):
    tag_str = ",".join('"' + t + '"' for t in tags)
    tx, ty, tz = translation
    return ("{Tags:[" + tag_str + "],"
            f"item:{{id:\"minecraft:amethyst_shard\",Count:1b,tag:{{CustomModelData:{cmd}}}}}," 
            f"transformation:{{translation:[{tx}f,{ty}f,{tz}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],"
            f"scale:[{scale}f,{scale}f,{scale}f]}},view_range:{view_range}f" + "}")


WEAPON_IDS = {1, 5}  # 昊天锤、七杀剑：手持武器；其余武魂：整身变身


def wuhun_form_transform(id_):
    """非器武魂变身：让 S 级模型脚底贴合玩家脚底、水平居中，整体约 2.25~2.6 格高，具备真实体积。"""
    xmin, xmax, ymin, ymax, zmin, zmax = _model_bounds(f"wuhun_{id_}")
    raw_h = max(0.35, (ymax - ymin) / 16.0)
    scale = round(min(3.4, max(1.3, 2.35 / raw_h)), 3)
    tx = round((8.0 - (xmin + xmax) / 2.0) / 16.0 * scale, 3)
    ty = round((8.0 - ymin) / 16.0 * scale, 3)
    tz = round((8.0 - (zmin + zmax) / 2.0) / 16.0 * scale, 3)
    return scale, (tx, ty, tz)


for d, b in {
    1: ["effect give @s minecraft:strength 1000000 0 true", "effect give @s minecraft:resistance 1000000 0 true"],
    2: ["effect give @s minecraft:speed 1000000 1 true", "effect give @s minecraft:jump_boost 1000000 1 true"],
    3: ["effect give @s minecraft:resistance 1000000 0 true", "effect give @s minecraft:speed 1000000 0 true"],
    4: ["effect give @s minecraft:regeneration 1000000 0 true", "effect give @s minecraft:absorption 1000000 0 true"],
    5: ["effect give @s minecraft:regeneration 1000000 0 true", "effect give @s minecraft:speed 1000000 0 true"],
}.items():
    fn(f"wuhun/buff_{d}", b)
fn("wuhun/buff", [f"execute if score @s dl_direction matches {d} run function douluo:gameplay/wuhun/buff_{d}" for d in range(1, 6)])

slot_assign_lines = [
    f"execute at @s if score @s dl_pid matches {s} run tag @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..3,sort=nearest,limit=1] add dl_wslot_{s}"
    for s in range(1, 9)
]
for id_, w in WUHUN_BY_ID.items():
    cmd = MARK_CMD_BASE + id_
    if id_ in WEAPON_IDS:
        continue
    scale, trans = wuhun_form_transform(id_)
    fn(f"wuhun/model_w{id_}", [
        f"execute at @s run summon minecraft:item_display ~ ~ ~ " + item_display_cmd(cmd, scale, ["dl_wuhun_model", f"dl_wuhun_m{id_}", "dl_v15"], trans, 8.0),
    ] + slot_assign_lines)
fn("wuhun/model_dispatch", [f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/wuhun/model_w{i}" for i in range(1, 17) if i not in WEAPON_IDS])

# 手持武魂（昊天锤 / 七杀剑）：服务端模组 WuhunManager 会读取这些标签在主手凝出武器并保存/恢复原物品
for id_ in sorted(WEAPON_IDS):
    w = WUHUN_BY_ID[id_]
    fn(f"wuhun/on_weapon_{id_}", [
        "tag @s remove dl_weapon_on",
        "tag @s remove dl_weapon_w1",
        "tag @s remove dl_weapon_w5",
        "tag @s add dl_wuhun_on",
        "tag @s add dl_weapon_on",
        f"tag @s add dl_weapon_w{id_}",
        "advancement grant @s only douluo:gameplay/possess",
        "playsound douluo:possess master @a ~ ~ ~ 0.9 1.0",
        "particle minecraft:end_rod ~ ~1 ~ 1.0 1.2 1.0 0.08 30",
        "function douluo:gameplay/wuhun/buff",
        title("@s", "actionbar", jtext(f"『{w['name']}』已凝聚于主手 · 左键近战，再按 G 收回", "gold", True)),
    ])

for id_, w in WUHUN_BY_ID.items():
    if id_ in WEAPON_IDS:
        continue
    fn(f"wuhun/on_form_{id_}", [
        "tag @s remove dl_weapon_on",
        "tag @s remove dl_weapon_w1",
        "tag @s remove dl_weapon_w5",
        "tag @s add dl_wuhun_on",
        "effect give @s minecraft:invisibility infinite 0 true",
        "advancement grant @s only douluo:gameplay/possess",
        "playsound douluo:possess master @a ~ ~ ~ 0.9 1.0",
        "particle minecraft:end_rod ~ ~1 ~ 1.2 1.5 1.2 0.08 40",
        "particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.15 40",
        "function douluo:gameplay/wuhun/buff",
    ] + [f"execute at @s if score @s dl_pid matches {s} run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..10]" for s in range(1, 9)] + [
        f"function douluo:gameplay/wuhun/model_w{id_}",
        title("@s", "title", jtext("武 魂 降 临", "gold", True)),
        title("@s", "subtitle", jtext(f"{w['name']} · 变身", "yellow")),
        "title @s times 5 30 10",
        title("@s", "actionbar", jtext(f"已变身『{w['name']}』 · 再按 G 收回武魂", "gold")),
    ])

fn("wuhun/on", [
    f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/wuhun/on_weapon_{i}" for i in sorted(WEAPON_IDS)
] + [
    f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/wuhun/on_form_{i}" for i in WUHUN_BY_ID if i not in WEAPON_IDS
])

off_lines = [
    "tag @s remove dl_wuhun_on",
    "tag @s remove dl_weapon_on",
] + [f"tag @s remove dl_weapon_w{i}" for i in range(1, 17)] + [
    "tag @s remove dl_possessing",
    "tag @s remove dl_zhenshining",
] + [f"execute if score @s dl_pid matches {s} run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..10]" for s in range(1, 9)] + [
    "effect clear @s minecraft:invisibility",
    "effect clear @s minecraft:strength",
    "effect clear @s minecraft:speed",
    "effect clear @s minecraft:resistance",
    "effect clear @s minecraft:jump_boost",
    "effect clear @s minecraft:regeneration",
    "effect clear @s minecraft:absorption",
    "effect clear @s minecraft:fire_resistance",
    "playsound minecraft:ui.button.click master @s ~ ~ ~ 0.5 0.8",
    title("@s", "actionbar", jtext("武魂已收回。", "gray")),
    "tag @s remove dl_wuhun_toggling",
]
fn("wuhun/off", off_lines)
fn("wuhun/toggle", [
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，请先右键使用武魂觉醒石。", "red")),
    "execute if score @s dl_awakened matches 1 if entity @s[tag=dl_wuhun_on] run tag @s add dl_wuhun_toggling",
    "execute if score @s dl_awakened matches 1 unless entity @s[tag=dl_wuhun_toggling] run function douluo:gameplay/wuhun/on",
    "execute if entity @s[tag=dl_wuhun_toggling] run function douluo:gameplay/wuhun/off",
    "execute if entity @s[tag=dl_wuhun_toggling] run tag @s remove dl_wuhun_toggling",
])

wtick = [
    "execute as @a[tag=dl_possessing] run tag @s remove dl_possessing",
    "execute as @a[tag=dl_zhenshining] run tag @s remove dl_zhenshining",
    "execute as @a[tag=dl_wuhun_on] at @s unless score @s dl_awakened matches 1 run function douluo:gameplay/wuhun/off",
    # 变身状态每秒刷新隐身，保证被牛奶/其他效果清除后自动恢复；第一人称由客户端模组额外屏蔽自身模型
    "execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on] run effect give @s minecraft:invisibility 60 0 true",
]
for s in range(1, 9):
    wtick.append(f"execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on,tag=dl_slot_{s}] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..5] run function douluo:gameplay/wuhun/model_dispatch")
# v16：只清理身边 6 格内没有任何“已变身玩家”的孤儿武魂模型；绝不按武魂槽位在整维度误杀正在变身的模型
for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
    wtick.append(f"execute in {dim} as @e[type=minecraft:item_display,tag=dl_wuhun_model] at @s unless entity @a[tag=dl_wuhun_on,tag=!dl_weapon_on,distance=..6] run kill @s")
for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
    wtick.append(f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_sx_model]")
    wtick.append(f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_zhen_model]")
fn("wuhun/tick", wtick)

# 旧入口兼容：如果旧存档/旧按钮仍在调用 possess/on、zhen/on，一律转到新 G 键开关（不生成旧展示实体）
fn("possess/on", ["function douluo:gameplay/wuhun/toggle"])
fn("zhen/on", ["function douluo:gameplay/wuhun/toggle"])
fn("possess/end", ["function douluo:gameplay/wuhun/off"])
fn("zhen/end", ["function douluo:gameplay/wuhun/off"])

# 模型跟随 tick（必须带 at @s，否则 ~ 相对坐标会落到世界原点）；v15 变身模型脚底对齐玩家脚底、随玩家朝向
mt = []
for s in range(1, 9):
    mt.append(f"execute as @a[tag=dl_wuhun_on,tag=dl_slot_{s}] at @s run tp @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s},distance=..6,sort=nearest,limit=1] ~ ~ ~ ~ 0")
mt.append("execute as @e[type=minecraft:item_display,tag=dl_ult_vfx] at @s run tp @s ~ ~ ~ ~4.0 ~")
fn("models_tick", mt)

# ====================================================================== 魂技
# 纯辅助/食物系武魂 1~4 魂技不破坏地形；部分纯自身增益/位移/治疗魂技同样不触发破坏
# （v29：第 5~10 魂技全部 16 武魂均带方块破坏，包括辅助/食物系的进攻型高阶魂技）
BREAK_SKIP = ({(w, s) for w in (13, 14, 15) for s in range(1, 5)}
              | {(1, 2), (3, 3), (4, 2), (5, 3), (6, 2), (9, 2), (10, 2), (12, 2), (16, 2)})
for slot in range(1, 11):
    nm = ORD_CN[slot - 1]
    cost = SKILL_MANA_COST[slot]
    need_rings = 9 if slot == 10 else slot
    need_text = "九环圆满（第 10 魂技·神技）" if slot == 10 else f"第{nm}魂环"
    fn(f"skills/cast_{slot}", [
        "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法施展魂技。", "red")),
        f"execute if score @s dl_awakened matches 1 unless score @s dl_rings matches {need_rings}.. run " + tell("@s", jtext(f"尚未满足条件：{need_text}，无法施展第{nm}魂技。", "red")),
        f"execute if score @s dl_awakened matches 1 if score @s dl_rings matches {need_rings}.. run function douluo:gameplay/skills/try_{slot}",
    ])
    fn(f"skills/try_{slot}", [
        f"execute if score @s dl_cd_skill{slot} matches 1.. run " + title("@s", "actionbar", jtext("魂技尚在冷却……", "gray")),
        f"execute if score @s dl_cd_skill{slot} matches ..0 if score @s dl_mana matches ..{cost - 1} run " + title("@s", "actionbar", jtext(f"魂力不足（需要 {cost} 点），无法施展魂技。", "red")),
        f"execute if score @s dl_cd_skill{slot} matches ..0 if score @s dl_mana matches {cost}.. run function douluo:gameplay/skills/fire_{slot}",
    ])
    fn(f"skills/fire_{slot}", [
        f"scoreboard players set @s dl_cd_skill{slot} {SKILL_CD[slot]}",
        f"scoreboard players remove @s dl_mana {cost}",
        "advancement grant @s only douluo:gameplay/skill_first",
        "playsound douluo:skill_cast player @a ~ ~ ~ 0.55 1.25",
        f"function douluo:gameplay/skills/break_{slot}",
        f"function douluo:gameplay/skills/dispatch_{slot}",
    ])
    # 魂技破坏地形：召唤标记交给服务端模组按品阶在野外炸出弹坑（区域/建筑内由模组自动跳过）
    fn(f"skills/break_{slot}", [
        f"execute if score @s dl_wuhun matches {wid} at @s anchored eyes positioned ^ ^ ^{5 + (slot - 4) if slot >= 5 else 4} run summon minecraft:marker ~ ~ ~ "
        + '{Tags:["dl_break_cast","dl_break_slot' + str(slot) + '"]}'
        for wid in range(1, 17) if (wid, slot) not in BREAK_SKIP
    ])
    fn(f"skills/dispatch_{slot}", [
        f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/skills/w{i}_s{slot}" for i in range(1, 17)
    ])

for id_, w in WUHUN_BY_ID.items():
    for slot in range(1, 5):
        fn(f"skills/w{id_}_s{slot}", OPS(id_, slot))
    for slot in range(5, 11):
        fn(f"skills/w{id_}_s{slot}", OPS6(id_, slot))

fn("skills/vfx_ult", [f"execute if score @s dl_wuhun matches {i} run function douluo:gameplay/skills/ult_w{i}" for i in range(1, 17)])
for id_, w in WUHUN_BY_ID.items():
    cmd = MARK_CMD_BASE + id_
    fn(f"skills/ult_w{id_}", [
        f"execute at @s anchored eyes positioned ^ ^1.1 ^3 run summon minecraft:item_display ~ ~ ~ " + item_display_cmd(cmd, "1.7", ["dl_ult_vfx"]),
        "schedule function douluo:gameplay/skills/vfx_cleanup 45t replace",
    ])
# v18：schedule 调度的函数会丢失维度上下文（落在主世界），原单行 kill 清不掉 Boss 战场里的真身特效；改为按维度逐一清理
fn("skills/vfx_cleanup", [
    "execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_ult_vfx]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_ult_vfx]",
    "execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_ult_vfx]",
])

# ====================================================================== 区域探索
for idx, b in enumerate(OVERWORLD_BIOMES, 1):
    fn(f"visit/mark_{idx}", [
        f"scoreboard players set @s dl_b{idx} 1",
        "scoreboard players add @s dl_visited 1",
        "playsound minecraft:ui.toast.in.master master @s ~ ~ ~ 0.55 1.2",
    ])
vc = [f"execute unless score @s dl_b{idx} matches 1 if biome ~ ~ ~ douluo:{b} run function douluo:gameplay/visit/mark_{idx}"
      for idx, b in enumerate(OVERWORLD_BIOMES, 1)]
fn("visit/check", vc)
fn("visit/m10", ["tag @s add dl_ex10", "advancement grant @s only douluo:gameplay/explore_10",
                 tell("@s", jtext("探索里程碑：已踏足 10 个不同区域！", "green", True)), bell()])
fn("visit/m20", ["tag @s add dl_ex20", "advancement grant @s only douluo:gameplay/explore_20",
                 tell("@s", jtext("探索里程碑：已踏足 20 个不同区域！", "green", True)), bell()])
fn("visit/m42", ["tag @s add dl_ex42", "advancement grant @s only douluo:gameplay/explore_all",
                 tell("@s", jtext("探索里程碑：踏遍全部 42 个斗罗区域！", "gold", True)), bell()])

# ====================================================================== 里程碑 / 杀戮之都
fn("milestones/k10", ["tag @s add dl_k10", "advancement grant @s only douluo:gameplay/hunter_10",
                      give_item("@s", "coin_gold", 15), tell("@s", jtext("悬赏里程碑：累计击杀 10 名敌人，获得 15 金魂币。", "green")), bell()])
fn("milestones/k50", ["tag @s add dl_k50", "advancement grant @s only douluo:gameplay/hunter_50",
                      give_item("@s", "coin_gold", 50), give_item("@s", "ring_crystal", 3),
                      tell("@s", jtext("悬赏里程碑：累计击杀 50 名敌人，获得 50 金魂币与 3 魂环结晶。", "green")), bell()])
fn("milestones/k200", ["tag @s add dl_k200", "advancement grant @s only douluo:gameplay/hunter_200",
                       give_item("@s", "coin_gold", 200), give_item("@s", "ring_crystal", 10),
                       tell("@s", jtext("悬赏里程碑：累计击杀 200 名敌人，获得 200 金魂币与 10 魂环结晶。", "gold")), bell()])

fn("shalu/on_enter", [
    "playsound douluo:shalu_ambient master @s ~ ~ ~ 0.9 1.0",
    title("@s", "title", jtext("杀 戮 之 都", "dark_red", True)),
    title("@s", "subtitle", jtext("没有规则，只有生存", "gray")),
    "title @s times 8 50 15",
    tell("@s", jtext("【杀戮之都】PvP 全面开放。累计击杀 100 名对手即可夺得「杀神」称号，并获得挑战杀戮之王·唐晨的资格。", "red")),
])
fn("shalu/hundred", [
    "tag @s add dl_hundred",
    "advancement grant @s only douluo:gameplay/shalu/hundred",
    give_item("@s", "coin_gold", 200),
    give_item("@s", "ring_crystal", 10),
    "playsound douluo:true_body master @a ~ ~ ~ 1.0 0.8",
    title("@s", "title", jtext("百 胜 · 杀 神", "dark_red", True)),
    title("@s", "subtitle", jtext("杀戮之王·唐晨的试炼已开启", "gold")),
    "title @s times 10 60 20",
    tell("@s", [jtext("你在杀戮之都达成百胜，获得 ", "gold"), jtext("杀神", "dark_red", True), jtext(" 称号与挑战唐晨的资格！", "gold")]),
])

# ====================================================================== 物品效果
fn("items/use_power_potion", [
    "function douluo:gameplay/train/refresh",
    "tag @s remove dl_potion_ok",
    "execute if score @s dl_power < @s dl_cap run tag @s add dl_potion_ok",
    "execute unless entity @s[tag=dl_potion_ok] run function douluo:gameplay/items/refund/common_power_potion",
    "execute unless entity @s[tag=dl_potion_ok] if score @s dl_rings matches 9 run " + tell("@s", jtext("魂力已达 99 级极限，药剂已退回。", "gold")),
    "execute unless entity @s[tag=dl_potion_ok] unless score @s dl_rings matches 9 run " + tell("@s", [jtext("已达当前等级上限 Lv.", "gold"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext(" / ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"}, jtext("，需吸收下一魂环突破，药剂已退回。", "gold")]),
    "execute if entity @s[tag=dl_potion_ok] run function douluo:gameplay/train/gain_10",
    "execute if entity @s[tag=dl_potion_ok] run playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4",
    "execute if entity @s[tag=dl_potion_ok] run particle minecraft:enchant ~ ~1 ~ 0.6 0.8 0.6 0.8 25",
    "execute if entity @s[tag=dl_potion_ok] run " + tell("@s", [jtext("饮下魂力药剂：修为 +10  →  Lv.", "aqua"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext("  修为 ", "gray"), {"score": {"name": "@s", "objective": "dl_exp"}, "color": "green"}, jtext("/", "gray"), {"score": {"name": "@s", "objective": "dl_exp_need"}, "color": "green"}, jtext("  上限 ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"}]),
    "tag @s remove dl_potion_ok",
])
fn("items/use_heal_potion", [
    "effect give @s minecraft:instant_health 1 2",
    "effect clear @s minecraft:poison",
    "effect clear @s minecraft:wither",
    "effect give @s minecraft:regeneration 4 0 true",
    tell("@s", jtext("饮下疗伤药：生命快速恢复，毒素被清除。", "red")),
])
fn("items/use_antidote", [
    "effect clear @s minecraft:poison",
    "effect clear @s minecraft:nausea",
    "effect clear @s minecraft:weakness",
    "effect give @s minecraft:regeneration 4 0 true",
    tell("@s", jtext("饮下解毒剂：毒素与虚弱尽消。", "green")),
])
fn("items/use_fairy_herb", [
    "function douluo:gameplay/train/refresh",
    "tag @s remove dl_herb_ok",
    "execute if score @s dl_power < @s dl_cap run tag @s add dl_herb_ok",
    "execute unless entity @s[tag=dl_herb_ok] run function douluo:gameplay/items/refund/common_fairy_herb",
    "execute unless entity @s[tag=dl_herb_ok] if score @s dl_rings matches 9 run " + tell("@s", jtext("魂力已达 99 级极限，仙草药力无处可纳，已退回。", "gold")),
    "execute unless entity @s[tag=dl_herb_ok] unless score @s dl_rings matches 9 run " + tell("@s", [jtext("已达当前等级上限 Lv.", "gold"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext(" / ", "gray"), {"score": {"name": "@s", "objective": "dl_cap"}, "color": "gold"}, jtext("，需吸收下一魂环突破，仙草已退回。", "gold")]),
    "execute if entity @s[tag=dl_herb_ok] run function douluo:gameplay/train/gain_30",
    "execute if entity @s[tag=dl_herb_ok] run effect give @s minecraft:absorption 30 2 true",
    "execute if entity @s[tag=dl_herb_ok] run effect give @s minecraft:regeneration 8 1 true",
    "execute if entity @s[tag=dl_herb_ok] run playsound douluo:ring_absorb master @s ~ ~ ~ 0.9 1.3",
    "execute if entity @s[tag=dl_herb_ok] run particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.5 1.2 0.15 50",
    "execute if entity @s[tag=dl_herb_ok] run " + tell("@s", [jtext("服下仙草·绮罗郁金香：修为 +30  →  Lv.", "light_purple"), {"score": {"name": "@s", "objective": "dl_power"}, "color": "yellow"}, jtext("，并获得护盾与再生。", "light_purple")]),
    "tag @s remove dl_herb_ok",
])
fn("items/use_storage_ring", [
    "give @s minecraft:shulker_box 1",
    "playsound minecraft:block.ender_chest.open master @s ~ ~ ~ 0.8 1.2",
    tell("@s", jtext("魂导器·储物戒展开：获得一个潜影盒。", "light_purple")),
])
_BOLT_ENEMY = ("type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,"
               "type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,"
               "type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem")
_bolt_lines = ["tag @s add dl_bolt_caster",
               "playsound douluo:skill_metal player @a ~ ~ ~ 0.55 1.6",
               "particle minecraft:crit ~ ~1.4 ~ 0.2 0.1 0.2 0.15 12"]
for _d, _r in ((2, 1.5), (5, 1.6), (8, 1.7), (11, 1.8)):
    _bolt_lines += [
        f"execute at @s anchored eyes positioned ^ ^ ^{_d} run particle minecraft:crit ~ ~ ~ 0.12 0.12 0.12 0.01 3",
        f"execute at @s anchored eyes positioned ^ ^ ^{_d} run damage @e[{_BOLT_ENEMY},distance=..{_r},sort=nearest,limit=1] 7 minecraft:player_attack by @p[tag=dl_bolt_caster]",
    ]
_bolt_lines.append("tag @s remove dl_bolt_caster")
fn("items/use_tangmen_bolt", _bolt_lines)

# ====================================================================== 任务书奖励函数
for ch in CHAPTERS:
    for qu in ch["quests"]:
        if not qu["reward_items"]:
            continue
        lines = [give_item("@s", key, cnt) for key, cnt in qu["reward_items"]]
        lines.append("playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3")
        fn("rewards/" + qu["qid"], lines)

# ====================================================================== pack.mcmeta
(ROOT / "pack.mcmeta").write_text(js({
    "pack": {"pack_format": 15, "description": "斗罗大陆 v17 魂师核心数据包（觉醒/魂力/魂环/魂技/G键变身/猎魂/任务进度/Boss动作魂技）"}
}) + "\n", encoding="utf-8")

print("datapack generated at", ROOT)

# v9 玩法扩展：Boss / 悬赏 / 区域势力 NPC / 魂骨 / PvP 区域控制
import dl_extra  # noqa: E402,F401