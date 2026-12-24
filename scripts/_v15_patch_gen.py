# -*- coding: utf-8 -*-
"""v15：把 gen_datapack.py 的武魂附体/真身改造为 G 键一键召唤武魂（变身/手持武器）与魂环显示。"""
from pathlib import Path

P = Path(__file__).resolve().parent / "gen_datapack.py"
text = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global text
    assert old in text, "missing: " + old[:100]
    text = text.replace(old, new, count)


# ---- load 提示 ----
rep('tell("@a", jtext("【斗罗大陆 v11】魂师玩法层已加载：按 C 打开魂师面板，数字键 1~4 释放魂技，长按 R 打开魂技轮盘。", "gold", True)),',
    'tell("@a", jtext("【斗罗大陆 v15】魂师玩法层已加载：按 C 打开魂师面板，按 G 一键召唤/收回武魂并开启魂环，数字键 1~4 释放魂技，长按 R 呼出左侧魂技栏。", "gold", True)),')

# ---- 首次进服提示 ----
rep('tell("@s", [jtext("觉醒后按 ", "yellow"), jtext("C", "gold", True), jtext(" 打开魂师面板；数字键 ", "yellow"), jtext("1~4", "gold", True), jtext(" 释放魂技，长按 ", "yellow"), jtext("R", "gold", True), jtext(" 打开魂技轮盘。", "gray")]),',
    'tell("@s", [jtext("觉醒后按 ", "yellow"), jtext("C", "gold", True), jtext(" 打开魂师面板；按 ", "yellow"), jtext("G", "gold", True), jtext(" 一键召唤武魂/开启魂环；数字键 ", "yellow"), jtext("1~4", "gold", True), jtext(" 释放魂技，长按 ", "yellow"), jtext("R", "gold", True), jtext(" 呼出左侧魂技栏。", "gray")]),')

# ---- player/tick：移除旧附体蓝量耗尽结束逻辑 ----
rep('    "execute if entity @s[tag=dl_possessing] if score @s dl_mana matches ..0 run function douluo:gameplay/possess/end",\n', '')

# ---- trigger 31 -> 武魂开关 ----
rep('    "execute if score @s dl_trigger matches 30 run function douluo:gameplay/meditate/use",\n',
    '    "execute if score @s dl_trigger matches 30 run function douluo:gameplay/meditate/use",\n'
    '    "execute if score @s dl_trigger matches 31 run function douluo:gameplay/wuhun/toggle",\n')

# ---- global/second_tick：武魂状态维护 ----
rep('    "execute as @a[scores={dl_mob_kills=200..}] at @s unless entity @s[tag=dl_k200] run function douluo:gameplay/milestones/k200",\n])',
    '    "execute as @a[scores={dl_mob_kills=200..}] at @s unless entity @s[tag=dl_k200] run function douluo:gameplay/milestones/k200",\n'
    '    "function douluo:gameplay/wuhun/tick",\n])')

# ---- 帮助文本 ----
old_help = '''    tell("@s", jtext("⑥ 魂技：数字键 1~4 直接释放，或长按 R 打开魂技轮盘（可用鼠标移动/AD 或 1~4 选技，松开 R 释放）；消耗魂力，魂力不足无法施展。武魂附体：右键武魂印记；武魂真身：四环后潜行+右键。", "white")),'''
new_help = '''    tell("@s", jtext("⑥ 武魂召唤：按 G 一键召唤/收回武魂并开启魂环。六翼天使、蓝电霸王龙、邪火凤凰、白虎、蓝银皇、七宝琉璃塔等非器武魂为「变身」：角色直接化作对应金色/S 级武魂真身（第一人称不会遮挡视野），再按 G 收回；昊天锤、七杀剑为「手持武魂」：按 G 直接凝于主手，左键近战，再按 G 收回原物品。旧的「武魂印记」已取消。", "white")),
    tell("@s", jtext("⑦ 魂技：数字键 1~4 直接释放，或长按 R 呼出屏幕左侧 10 格魂技侧边栏（滚轮上下选择 1~10 格，松开 R 释放；当前开放 1~4 魂技）；消耗魂力，魂力不足无法施展。", "white")),'''
rep(old_help, new_help)
rep('    tell("@s", jtext("⑦ 魂技破坏：魂技只在主世界野外可破坏地形；城内区域、Boss 挑战维度与杀戮之都禁止破坏方块。", "gold")),',
    '    tell("@s", jtext("⑧ 魂技破坏：魂技只在主世界野外可破坏地形；城内区域、Boss 挑战维度与杀戮之都禁止破坏方块。", "gold")),')
rep('    tell("@s", jtext("⑧ 物品用法：请对空气或地面右键使用物品（不要对着箱子/门等可交互方块）。", "yellow")),',
    '    tell("@s", jtext("⑨ 物品用法：请对空气或地面右键使用物品（不要对着箱子/门等可交互方块）。", "yellow")),')
rep('    tell("@s", jtext("⑨ 常用指令：/function douluo:help 地标传送；/function douluo:shalu/help 杀戮之都；/trigger dl_trigger set 14 查看常驻 NPC 列表。", "gray")),',
    '    tell("@s", jtext("⑩ 常用指令：/function douluo:help 地标传送；/function douluo:shalu/help 杀戮之都；/trigger dl_trigger set 14 查看常驻 NPC 列表；/function douluo:tp/xingdou_lake 直达中心湖。", "gray")),')

# ---- 觉醒不再发放武魂印记 ----
rep('''        mark_item(id_),
        badge_item(),''', '''        badge_item(),''')
rep('''        tell("@s", jtext("已发放：武魂印记、魂师徽章、魂力药剂×2、猎魂令×1。按 C 打开魂师面板点击「修炼」即可开始修炼！", "aqua")),
        tell("@s", jtext("【如何开启魂环】前往猎魂森林/星斗大森林等魂兽区域，右键「猎魂令」召唤魂兽，击杀后拾取魂环并右键吸收；第一魂环需要魂力达到 10 级。", "yellow")),''',
    '''        tell("@s", jtext("已发放：魂师徽章、魂力药剂×2、猎魂令×1。按 G 一键召唤武魂/开启魂环，按 C 打开魂师面板点击「修炼」即可开始修炼！", "aqua")),
        tell("@s", jtext("【如何开启魂环】前往星斗大森林/猎魂森林/落日森林/极北之地或主世界野外猎杀魂兽，击杀后拾取魂环并右键吸收；每 10 级需吸收一枚新魂环才能继续突破等级上限。", "yellow")),''')

# ---- rc_mark：旧印记不再触发附体 ----
old_rcmark_start = text.index('fn("items/rc_mark", [')
old_rcmark_end = text.index('\n', text.index('])', old_rcmark_start))
text = text[:old_rcmark_start] + '''fn("items/rc_mark", [
    tell("@s", jtext("旧的「武魂印记」已取消：现在直接按 G 键即可一键召唤/收回武魂并开启魂环（器武魂凝于手中，其余武魂直接变身）。", "yellow")),
])''' + text[old_rcmark_end:]

# ---- 替换武魂附体/真身整块 ----
START = "# ====================================================================== 武魂附体 / 真身\n"
END = "# ====================================================================== 魂技\n"
i0 = text.index(START)
i1 = text.index(END)
new_block = r'''# ====================================================================== 武魂召唤（v15：G 键变身 / 手持武魂）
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
        f"execute at @s run summon minecraft:item_display ~ ~ ~ " + item_display_cmd(cmd, scale, ["dl_wuhun_model", f"dl_wuhun_m{id_}"], trans, 8.0),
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
] + [f"execute if score @s dl_pid matches {s} run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s}]" for s in range(1, 9)] + [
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
]
fn("wuhun/off", off_lines)
fn("wuhun/toggle", [
    "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，请先右键使用武魂觉醒石。", "red")),
    "execute if score @s dl_awakened matches 1 if entity @s[tag=dl_wuhun_on] run function douluo:gameplay/wuhun/off",
    "execute if score @s dl_awakened matches 1 unless entity @s[tag=dl_wuhun_on] run function douluo:gameplay/wuhun/on",
])

wtick = [
    "execute as @a[tag=dl_possessing] run tag @s remove dl_possessing",
    "execute as @a[tag=dl_zhenshining] run tag @s remove dl_zhenshining",
    "execute as @a[tag=dl_wuhun_on] at @s unless score @s dl_awakened matches 1 run function douluo:gameplay/wuhun/off",
    # 变身状态每秒刷新隐身，保证被牛奶/其他效果清除后自动恢复；第一人称由客户端模组额外屏蔽自身模型
    "execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on] run effect give @s minecraft:invisibility 60 0 true",
    "execute as @a[tag=dl_wuhun_on,tag=!dl_weapon_on] at @s unless entity @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..5] run function douluo:gameplay/wuhun/model_dispatch",
]
for s in range(1, 9):
    for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
        wtick.append(f"execute in {dim} unless entity @a[tag=dl_wuhun_on,tag=dl_slot_{s}] run kill @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s}]")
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
    mt.append(f"execute as @a[tag=dl_wuhun_on,tag=dl_slot_{s}] at @s run tp @e[type=minecraft:item_display,tag=dl_wuhun_model,tag=dl_wslot_{s}] ~ ~ ~ ~ 0")
mt.append("execute as @e[type=minecraft:item_display,tag=dl_ult_vfx] at @s run tp @s ~ ~ ~ ~4.0 ~")
fn("models_tick", mt)

'''
text = text[:i0] + new_block + text[i1:]
P.write_text(text, encoding="utf-8")
print("gen_datapack.py patched v15")