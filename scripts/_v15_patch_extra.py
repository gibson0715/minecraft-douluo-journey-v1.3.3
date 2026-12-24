# -*- coding: utf-8 -*-
"""v15：dl_extra.py 补丁 —— 巨兽 21 格、Boss 战场状态机/防瞬赢、Boss 模型跨维度跟随、残模型清理、1.5 版资料。"""
from pathlib import Path

P = Path(__file__).resolve().parent / "dl_extra.py"
text = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global text
    assert old in text, "MISSING:\n" + old[:240]
    text = text.replace(old, new, count)


# ---------------------------------------------------------------- 常量/辅助
rep('S = "minecraft:snowball"\n',
    'S = "minecraft:snowball"\n'
    'RP_ITEM = HERE.parent / "resourcepack" / "Douluo_Gameplay" / "assets" / "douluo" / "models" / "item"\n'
    '\n'
    'def _bounds(name):\n'
    '    data = json.loads((RP_ITEM / (name + ".json")).read_text(encoding="utf-8"))\n'
    '    xs, ys, zs = [], [], []\n'
    '    for e in data.get("elements", []):\n'
    '        f, t = e["from"], e["to"]\n'
    '        xs += [f[0], t[0]]; ys += [f[1], t[1]]; zs += [f[2], t[2]]\n'
    '    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)\n'
    '\n'
    'def _boss_model_name(b):\n'
    '    return {"titan_ape": "boss_1", "azure_bull_python": "boss_2"}.get(b["key"], "")\n'
    '\n'
    'def boss_display_dy(b):\n'
    '    """ItemDisplay 相对 Boss 脚底的竖直偏移：让模型最低点正好落在 Boss 所站地面。"""\n'
    '    nm = _boss_model_name(b)\n'
    '    if nm:\n'
    '        _, _, ymin, _, _, _ = _bounds(nm)\n'
    '        return round((8.0 - ymin) / 16.0 * b["scale"], 2)\n'
    '    return round(b["scale"] * 0.5, 2)\n'
    '\n'
    'def boss_height_blocks(b):\n'
    '    nm = _boss_model_name(b)\n'
    '    if nm:\n'
    '        _, _, ymin, ymax, _, _ = _bounds(nm)\n'
    '        return (ymax - ymin) / 16.0 * b["scale"]\n'
    '    return b["scale"]\n'
)

# ---------------------------------------------------------------- 两大 Boss 放大到 21 格
rep('dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", cmd=2231, req=20, model_cmd=4001, scale=4.2,',
    'dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", cmd=2231, req=20, model_cmd=4001, scale=17.5,')
rep('dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", cmd=2232, req=20, model_cmd=4002, scale=4.2,',
    'dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", cmd=2232, req=20, model_cmd=4002, scale=17.5,')

# ---------------------------------------------------------------- Boss 载体：稳定不消失、不移动（NoAI），模型更高视距
rep('def boss_mob_nbt(b):\n',
    'def boss_mob_nbt(b):\n')
rep('''           f"Health:{b['hp']}.0f,CustomName:'" + name_json + "',CustomNameVisible:1b,PersistenceRequired:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],"''',
    '''           f"Health:{b['hp']}.0f,CustomName:'" + name_json + "',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],"''')

rep('f"scale:[{scale}f,{scale}f,{scale}f]}},view_range:8.0f" + "}")', 'f"scale:[{scale}f,{scale}f,{scale}f]}},view_range:64.0f" + "}")')

# ---------------------------------------------------------------- 挑战令实际召唤 do_<key>
old_do = '''    if b["key"] == "deep_sea_whale":
        do.append(f"execute at @s positioned ^ ^ ^6 run summon minecraft:{b['mob']} ~ ~ ~ " + boss_mob_nbt(b))
        do.append(f"execute at @s positioned ^ ^ ^6 run summon minecraft:marker ~ ~ ~ {{Tags:[\\"dl_boss_anchor\\",\\"dl_boss_anchor_{key}\\"]}}")
    else:
        do.append(f"execute at @s positioned ^ ^ ^4 run summon minecraft:{b['mob']} ~ ~ ~ " + boss_mob_nbt(b))
        do.append(f"execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {{Tags:[\\"dl_boss_anchor\\",\\"dl_boss_anchor_{key}\\"]}}")
    if b.get("model_cmd"):
        tags = ["dl_boss_model", "dl_boss_model_" + key]
        model_off = 6 if b["key"] == "deep_sea_whale" else 4
        do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:item_display ~ ~{round(b['scale'] * 0.5, 2)} ~ " + display_cmd(b["model_cmd"], b["scale"], tags))'''
new_do = '''    model_off = (10 if b["key"] in ("titan_ape", "azure_bull_python") else (6 if b["key"] == "deep_sea_whale" else 4))
    do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:{b['mob']} ~ ~ ~ " + boss_mob_nbt(b))
    do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:marker ~ ~ ~ {{Tags:[\\"dl_boss_anchor\\",\\"dl_boss_anchor_{key}\\"]}}")
    if b.get("model_cmd"):
        tags = ["dl_boss_model", "dl_boss_model_" + key]
        do.append(f"execute at @s positioned ^ ^ ^{model_off} run summon minecraft:item_display ~ ~{boss_display_dy(b)} ~ " + display_cmd(b["model_cmd"], b["scale"], tags))'''
rep(old_do, new_do)

# 能力函数第一行：给对应 anchor 打上“已开战”标签（只有 Boss 实际存活 ≥1 秒才可能进入胜利判定）
rep('''    ab = [
        "playsound douluo:boss_roar_" + {"titan_ape": "ape", "azure_bull_python": "dragon", "deep_sea_whale": "whale", "ice_scorpion": "scorpion"}.get(key, "ape") + " master @a ~ ~ ~ 0.35 1.2",
    ]''',
    '''    ab = [
        f"tag @e[type=minecraft:marker,tag=dl_boss_anchor_{key},tag=!dl_boss_armed_{key},distance=..12,limit=1] add dl_boss_armed_{key}",
        "playsound douluo:boss_roar_" + {"titan_ape": "ape", "azure_bull_python": "dragon", "deep_sea_whale": "whale", "ice_scorpion": "scorpion"}.get(key, "ape") + " master @a ~ ~ ~ 0.35 1.2",
    ]''')

# 巨人 Boss 能力范围放大到覆盖模型下半身（站在巨兽脚下也能打到玩家）
rep('''    if key == "titan_ape":
        ab += [
            "particle minecraft:explosion_emitter ~ ~ ~ 0.5 0.3 0.5 0 1",
            "particle minecraft:block minecraft:stone ~ ~0.2 ~ 3.0 0.1 3.0 0.15 30",
            boss_dmg(key, 6, 4, "magic"),
            "effect give @a[distance=..6] minecraft:slowness 3 1 true",
        ]
    elif key == "azure_bull_python":
        ab += [
            "particle minecraft:electric_spark ~ ~0.5 ~ 3.0 0.5 3.0 0.2 40",
            boss_dmg(key, 8, 5, "lightning_bolt"),
            "particle minecraft:end_rod ~ ~1 ~ 2.5 0.3 2.5 0.05 20",
        ]''',
    '''    if key == "titan_ape":
        ab += [
            "particle minecraft:explosion_emitter ~ ~ ~ 0.5 0.3 0.5 0 1",
            "particle minecraft:block minecraft:stone ~ ~0.2 ~ 6.0 0.1 6.0 0.15 60",
            boss_dmg(key, 13, 4, "magic"),
            "effect give @a[distance=..13] minecraft:slowness 3 1 true",
        ]
    elif key == "azure_bull_python":
        ab += [
            "particle minecraft:electric_spark ~ ~0.5 ~ 6.0 0.5 6.0 0.2 80",
            boss_dmg(key, 14, 5, "lightning_bolt"),
            "particle minecraft:end_rod ~ ~1 ~ 5.0 0.3 5.0 0.05 50",
        ]''')

# victory_<key>：离开战场时重置状态机
rep('''        "scoreboard players set #arena dl_arena_busy 0",
        f"execute in {ret_dim} as @a[tag=dl_in_arena] run tp @s {rx} {ry} {rz} {b.get('return_yaw', 0)} 0",''',
    '''        "scoreboard players set #arena dl_arena_busy 0",
        "scoreboard players set #arena dl_arena_stage 0",
        "scoreboard players set #arena dl_arena_timer 0",
        "scoreboard players set #arena dl_arena_boss 0",
        f"execute in {ret_dim} as @a[tag=dl_in_arena] run tp @s {rx} {ry} {rz} {b.get('return_yaw', 0)} 0",''')

# ---------------------------------------------------------------- 重写 Boss 战场生成/状态机整段（从 for b in BOSSES: 到 sb 模型跟随之前）
a0 = text.index("for b in BOSSES:\n    key = b[\"key\"]\n    ret_dim = b.get(\"return_dim\"")
a1 = text.index("# Boss 进度（手动 grant，仅用于任务书图鉴）")
new_arena = r'''ARENA_SPAWN = (0.5, ARENA_Y, 14.5)

# 竞技场 Boss 刷新点：boss/spawn_<key>（唯一生成入口，供 do_/arena 共用；坐标由调用方 positioned 决定）
for b in BOSSES:
    key = b["key"]
    sp = [
        f"summon minecraft:{b['mob']} ~ ~ ~ " + boss_mob_nbt(b),
        f"summon minecraft:marker ~ ~ ~ {{Tags:[\"dl_boss_anchor\",\"dl_boss_anchor_{key}\"]}}",
    ]
    if b.get("model_cmd"):
        sp.append(f"summon minecraft:item_display ~ ~{boss_display_dy(b)} ~ " + display_cmd(b["model_cmd"], b["scale"], ["dl_boss_model", "dl_boss_model_" + key]))
    fn(f"boss/spawn_{key}", sp)

for bi, b in enumerate(BOSSES):
    key = b["key"]
    ret_dim = b.get("return_dim", "minecraft:overworld")
    rx, ry, rz = b.get("return_pos", (0, 70, 0))
    enter = [
        # 先彻底清场（含旧 anchor/模型/残留物品、上一位玩家的 dl_in_arena），再传送；生成延后到下一阶段，避免跨维度当 tick 实体未加载导致误判胜利
        "function douluo:gameplay/boss/arena_reset",
        "scoreboard players set #arena dl_arena_busy 1",
        "scoreboard players set #arena dl_arena_stage 1",
        "scoreboard players set #arena dl_arena_timer 20",
        "scoreboard players set #arena dl_arena_retry 0",
        f"scoreboard players set #arena dl_arena_boss {bi + 1}",
        "tag @a[distance=..16] add dl_in_arena",
        f"execute in douluo:boss_arena as @a[tag=dl_in_arena] run tp @s 0.5 {ARENA_Y} 0.5 0 0",
        "execute in douluo:boss_arena positioned 0.5 " + str(ARENA_Y) + " 0.5 run playsound douluo:true_body master @a[tag=dl_in_arena] ~ ~ ~ 1.0 0.9",
        "title @a[tag=dl_in_arena] title " + qarg(jtext(f"『{b['name']}』", "red", True)),
        "title @a[tag=dl_in_arena] subtitle " + qarg(jtext("Boss 战场 · 禁止破坏方块 · 击败即可返回", "gold")),
        "title @a[tag=dl_in_arena] times 8 50 16",
        "tellraw @a[tag=dl_in_arena] " + qarg([jtext("【Boss 战场】已进入独立挑战维度，", "gold"), jtext("在这里无法破坏或放置任何方块", "red", True), jtext("；附近 16 格内的队友一同参战。", "gold")]),
        "tag @a remove dl_arena_ready",
    ]
    fn(f"boss/arena_enter_{key}", enter)

    leave = [
        "scoreboard players set #arena dl_arena_busy 0",
        "scoreboard players set #arena dl_arena_stage 0",
        "scoreboard players set #arena dl_arena_timer 0",
        "scoreboard players set #arena dl_arena_boss 0",
        f"execute in {ret_dim} as @a[tag=dl_in_arena] run tp @s {rx} {ry} {rz} {b.get('return_yaw', 0)} 0",
        "title @a[tag=dl_in_arena] title " + qarg(jtext("挑 战 胜 利", "gold", True)),
        f"title @a[tag=dl_in_arena] subtitle " + qarg(jtext("已返回「" + b["name"] + "」所在处", "gray")),
        "title @a[tag=dl_in_arena] times 8 45 15",
        f"tellraw @a[tag=dl_in_arena] " + qarg(jtext(f"已从 Boss 战场返回「{b['where']}」。", "aqua")),
        "tag @a remove dl_in_arena",
    ]
    fn(f"boss/arena_leave_{key}", leave)

    req = b["req"]
    cond = f"if score @s dl_awakened matches 1 if score @s dl_power matches {req}.."
    if b.get("require_tag"):
        cond += f" if entity @s[tag={b['require_tag']}]"
    try_lines = [
        "tag @s remove dl_arena_ok",
        f"execute {cond} unless score #arena dl_arena_busy matches 1 run tag @s add dl_arena_ok",
        "execute unless score @s dl_awakened matches 1 run " + tell("@s", jtext("你尚未觉醒武魂，无法发起 Boss 挑战。", "red")),
        f"execute if score @s dl_awakened matches 1 if score @s dl_power matches ..{req - 1} run " + tell("@s", jtext(f"挑战『{b['name']}』需要魂力达到 {req} 级，先提升修为并吸收魂环吧。", "red")),
    ]
    if b.get("require_tag"):
        try_lines.append("execute if score @s dl_awakened matches 1 unless entity @s[tag=" + b["require_tag"] + "] run " + tell("@s", jtext("唐晨只接受杀戮之都百胜者的挑战：请先在地狱杀戮场累计 100 场胜利。", "dark_red")))
    try_lines += [
        "execute if score #arena dl_arena_busy matches 1 if score @s dl_awakened matches 1 if score @s dl_power matches " + str(req) + ".. run " + tell("@s", jtext("另一场 Boss 挑战正在进行，请稍候片刻再发起。", "yellow")),
        f"execute if entity @s[tag=dl_arena_ok] run function douluo:gameplay/boss/arena_enter_{key}",
        "tag @s remove dl_arena_ok",
    ]
    fn(f"boss/arena_try_{key}", try_lines)

fn("boss/arena_reset", [
    "execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_boss_model]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:marker,tag=dl_boss_anchor]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item]",
    "tag @a remove dl_in_arena",
    "scoreboard players set #arena dl_arena_busy 0",
    "scoreboard players set #arena dl_arena_stage 0",
    "scoreboard players set #arena dl_arena_timer 0",
    "scoreboard players set #arena dl_arena_retry 0",
    "scoreboard players set #arena dl_arena_boss 0",
])
fn("boss/arena_left_player", [
    "tag @s remove dl_in_arena",
    tell("@s", jtext("你已离开 Boss 战场（视为中途退出），战场会在无人时自动清理。", "yellow")),
])

# 由 #arena dl_arena_boss 分发到当前挑战 Boss 的生成函数（执行位置固定为 ARENA_SPAWN）
fn("boss/arena_spawn_dispatch", [
    f"execute if score #arena dl_arena_boss matches {bi + 1} run function douluo:gameplay/boss/spawn_{b['key']}" for bi, b in enumerate(BOSSES)
])
# 给当前战场 anchor 立即打上“已开战”标签（仅在确认 Boss 实体存在后调用）
arm = []
for bi, b in enumerate(BOSSES):
    arm.append(f"execute if score #arena dl_arena_boss matches {bi + 1} in douluo:boss_arena run tag @e[type=minecraft:marker,tag=dl_boss_anchor_{b['key']},tag=!dl_boss_armed_{b['key']}] add dl_boss_armed_{b['key']}")
fn("boss/arena_arm_dispatch", arm)

fn("boss/arena_spawn_attempt", [
    "execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_boss_model]",
    "execute in douluo:boss_arena run kill @e[type=minecraft:marker,tag=dl_boss_anchor]",
    f"execute in douluo:boss_arena positioned {ARENA_SPAWN[0]} {ARENA_SPAWN[1]} {ARENA_SPAWN[2]} run function douluo:gameplay/boss/arena_spawn_dispatch",
    "scoreboard players set #arena dl_arena_stage 2",
    "scoreboard players set #arena dl_arena_timer 70",
])

fn("boss/arena_retry", [
    "scoreboard players add #arena dl_arena_retry 1",
    "execute if score #arena dl_arena_retry matches 4.. run function douluo:gameplay/boss/arena_abort",
    "execute if score #arena dl_arena_retry matches ..3 run function douluo:gameplay/boss/arena_spawn_attempt",
])

fn("boss/arena_grace_done", [
    "execute in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_arm_dispatch",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run scoreboard players set #arena dl_arena_stage 3",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] title " + qarg(jtext("战 斗 开 始", "red", True)),
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] subtitle " + qarg(jtext("击败 Boss 即可获胜", "gold")),
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] times 5 30 10",
    "execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run playsound douluo:boss_roar_ape master @a[tag=dl_in_arena] ~ ~ ~ 0.9 1.0",
])

# 尝试 3 次仍无法让 Boss 稳定存活：中止挑战并送回原处，绝不发奖
abort = [
    "tellraw @a[tag=dl_in_arena] " + qarg(jtext("Boss 未能稳定降临，本次挑战已取消（不发放奖励，不计入胜负）。请重新发起挑战。", "red")),
]
for bi, b in enumerate(BOSSES):
    ret_dim = b.get("return_dim", "minecraft:overworld")
    rx, ry, rz = b.get("return_pos", (0, 70, 0))
    abort.append(f"execute if score #arena dl_arena_boss matches {bi + 1} in {ret_dim} as @a[tag=dl_in_arena] run tp @s {rx} {ry} {rz} {b.get('return_yaw', 0)} 0")
abort += [
    "tag @a remove dl_in_arena",
    "function douluo:gameplay/boss/arena_reset",
]
fn("boss/arena_abort", abort)

fn("boss/arena_tick", [
    "execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0",
    "execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset",
    # 阶段 1：进入维度后等待 1 秒，让区块与玩家实体完全加载
    "execute if score #arena dl_arena_stage matches 1 run scoreboard players remove #arena dl_arena_timer 1",
    "execute if score #arena dl_arena_stage matches 1 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_spawn_attempt",
    # 阶段 2：生成校验保护期（70 tick）；第 40 tick 若未发现 Boss 立即重试；保护期结束确认 Boss 存活才进入战斗阶段
    "execute if score #arena dl_arena_stage matches 2 run scoreboard players remove #arena dl_arena_timer 1",
    "execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches 30 in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry",
    "execute if score #arena dl_arena_stage matches 2 if score #arena dl_arena_timer matches ..0 run function douluo:gameplay/boss/arena_grace_done",
    # 阶段 3：正式战斗中持续补打“已开战”标签；anchor 丢失才终止（Boss 死亡由 check_victory 发奖）
    "execute if score #arena dl_arena_stage matches 3 run function douluo:gameplay/boss/arena_arm_dispatch",
    "execute if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset",
])

fn("boss/arena_watch", [
    "execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset",
    "execute if score #arena dl_arena_busy matches 1 if score #arena dl_arena_stage matches 3 in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] unless entity @e[type=minecraft:marker,tag=dl_boss_anchor] run function douluo:gameplay/boss/arena_reset",
])

# 通用分发：能力/模型跟随/胜利检测（只有 Boss 实际存活并激活过，anchor 才带 dl_boss_armed_<key>；胜利必须有此门槛）
fn("boss/ability_tick", [
    f"execute if entity @s[tag=dl_boss_{b['key']}] run function douluo:gameplay/boss/ability_{b['key']}" for b in BOSSES
])
fn("boss/check_victory", [
    f"execute if entity @e[type=minecraft:marker,tag=dl_boss_anchor_{b['key']},tag=dl_boss_armed_{b['key']}] unless entity @e[type=!minecraft:player,tag=dl_boss_{b['key']}] run function douluo:gameplay/boss/victory_{b['key']}" for b in BOSSES
])
fn("items/rc_boss_token", [
    KILL_NEAR,
] + [f"execute if score #cmd dl_tmp matches {b['cmd']} run function douluo:gameplay/boss/use_{b['key']}" for b in BOSSES])

# 模型跟随追加到 models_tick（v15：主世界 / 杀戮之都 / Boss 战场三个维度都跟随，模型旋转）
mt_lines = []
for b in BOSSES:
    if b.get("model_cmd"):
        for dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
            mt_lines.append(
                f"execute in {dim} as @e[type=!minecraft:player,tag=dl_boss_{b['key']},limit=1] at @s run tp @e[type=minecraft:item_display,tag=dl_boss_model_{b['key']}] ~ ~{boss_display_dy(b)} ~")
            mt_lines.append(
                f"execute in {dim} as @e[type=minecraft:item_display,tag=dl_boss_model_{b['key']}] at @s run tp @s ~ ~ ~ ~1.6 ~")
if mt_lines:
    append_fn("models_tick", mt_lines)

'''
text = text[:a0] + new_arena + text[a1:]

# ---------------------------------------------------------------- 剧情 NPC 巨兽 21 格、清理旧模型
rep('dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", dim="minecraft:overworld", pos=(1984, 75, 422), cmd=7020, scale=6.0,',
    'dict(key="titan_ape", name="泰坦巨猿", title="星斗大森林之王·二明", dim="minecraft:overworld", pos=(1984, 75, 422), cmd=7020, scale=17.5,')
rep('dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", dim="minecraft:overworld", pos=(1984, 74, 442), cmd=7021, scale=6.0,',
    'dict(key="azure_bull_python", name="天青牛蟒", title="星斗大森林帝皇·大明", dim="minecraft:overworld", pos=(1984, 74, 442), cmd=7021, scale=17.5,')

old_story_spawn = text[text.index('GIANT_KEYS = {"titan_ape", "azure_bull_python"}'):text.index('fn("setup/world_story_npcs", spawn_story)')]
new_story_spawn = r'''GIANT_KEYS = {"titan_ape", "azure_bull_python"}
spawn_story = []
giant_kill_by_key = {}
for n in STORY_NPCS:
    key, x, y, z, dim, cmd = n["key"], n["pos"][0], n["pos"][1], n["pos"][2], n["dim"], n["cmd"]
    s = n["scale"]
    is_giant = key in GIANT_KEYS
    if is_giant:
        bm = "boss_1" if key == "titan_ape" else "boss_2"
        _, _, ymin, ymax, _, _ = _bounds(bm)
        ydisp = round(y + (8.0 - ymin) / 16.0 * s, 2)
        height = (ymax - ymin) / 16.0 * s
        label_y = round(y + height + 0.9, 2)
        view_range = 128.0
    else:
        ydisp = round(y + 0.5 * s, 2)
        label_y = round(y + 1.85 + 0.35 * s, 2)
        view_range = 32.0
    nbt_disp = ("{Tags:[\"dl_story_model\",\"dl_story_model_" + key + "\",\"dl_v15\"],"
                "item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:" + str(cmd) + "}},"
                "transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],"
                f"scale:[{s}f,{s}f,{s}f]}},view_range:{view_range}f" + "}")
    name_comp = {"text": n["name"], "color": "gold", "bold": True,
                 "extra": [{"text": "\n" + n["title"], "color": "gray", "bold": False}]}
    nbt_text = ("{Tags:[\"dl_story_name\",\"dl_story_name_" + key + "\",\"dl_v15\"],billboard:\"center\",alignment:\"center\","
                "default_background:0b,background:0,shadow:1b,see_through:0b,"
                f"view_range:{view_range}f,text:'" + js(name_comp).replace("\\", "\\\\") + "'}")
    spawn_story += [
        f"execute in {dim} positioned {x} {y} {z} unless entity @e[type=minecraft:marker,tag=dl_story_{key},tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {{Tags:[\"dl_story_npc\",\"dl_story_{key}\",\"dl_v15\"]}}",
        f"execute in {dim} positioned {x} {y} {z} unless entity @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=dl_v15,distance=..24] run summon minecraft:item_display {x} {ydisp} {z} " + nbt_disp,
        f"execute in {dim} positioned {x} {y} {z} unless entity @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=dl_v15,distance=..24] run summon minecraft:text_display {x} {label_y} {z} " + nbt_text,
    ]
    if is_giant:
        # 清掉旧版小模型、旧版六翼天使/附体/真身残留展示实体，再按全新 21 格巨兽重建（每秒 ensure 都保证场景干净）
        giant_kill_by_key[key] = [
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=dl_wuhun_model]",
            f"execute in {dim} positioned {x} {y} {z} run kill @e[type=minecraft:item_display,distance=..48,tag=!dl_v15,tag=!dl_boss_model]",
            f"execute in {dim} run kill @e[type=minecraft:marker,tag=dl_story_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:item_display,tag=dl_story_model_{key},tag=!dl_v15]",
            f"execute in {dim} run kill @e[type=minecraft:text_display,tag=dl_story_name_{key},tag=!dl_v15]",
        ]
'''
text = text.replace(old_story_spawn, new_story_spawn)

rep('''fn("setup/world_story_npcs", spawn_story)
fn("story/migrate_v14_giants", [line for key in ("titan_ape", "azure_bull_python") for line in giant_kill_by_key[key]])''',
    '''fn("setup/world_story_npcs", spawn_story)
_mig = []
for _dim in ("minecraft:overworld", "douluo:slaughter_city", "douluo:boss_arena"):
    _mig += [
        f"execute in {_dim} run kill @e[type=minecraft:item_display,tag=dl_sx_model]",
        f"execute in {_dim} run kill @e[type=minecraft:item_display,tag=dl_zhen_model]",
        f"execute in {_dim} run kill @e[type=minecraft:item_display,tag=dl_story_model,tag=!dl_v15]",
        f"execute in {_dim} run kill @e[type=minecraft:text_display,tag=dl_story_name,tag=!dl_v15]",
        f"execute in {_dim} run kill @e[type=minecraft:marker,tag=dl_story_npc,tag=!dl_v15]",
    ]
for key in ("titan_ape", "azure_bull_python"):
    _mig += giant_kill_by_key[key]
fn("story/migrate_v14_giants", _mig)''')

# 对话扫描：巨兽交互半径放大（避免玩家必须钻进 21 格模型内部才能对话）
old_scan = '''    scan.append(f"execute at @s if entity @e[type=minecraft:marker,tag=dl_story_{key},distance=..5] run scoreboard players set @s dl_story_near {STORY_TRIG[key]}")'''
new_scan = '''    _rad = 22 if key in ("titan_ape", "azure_bull_python") else 5
    scan.append(f"execute at @s if entity @e[type=minecraft:marker,tag=dl_story_{key},distance=..{_rad}] run scoreboard players set @s dl_story_near {STORY_TRIG[key]}")'''
rep(old_scan, new_scan)

# load 增加战场状态机计分板与 forccload 战场区块、tick 追加 arena_tick
rep('''append_fn("load", [
    "scoreboard objectives add dl_story_near dummy",
    "scoreboard objectives add dl_story_shown dummy",
    "scoreboard objectives add dl_arena_busy dummy",
    "function douluo:gameplay/setup/world_story_npcs",
    "function douluo:gameplay/story/migrate_v14_giants",
])''',
    '''append_fn("load", [
    "scoreboard objectives add dl_story_near dummy",
    "scoreboard objectives add dl_story_shown dummy",
    "scoreboard objectives add dl_arena_busy dummy",
    "scoreboard objectives add dl_arena_stage dummy",
    "scoreboard objectives add dl_arena_timer dummy",
    "scoreboard objectives add dl_arena_boss dummy",
    "scoreboard objectives add dl_arena_retry dummy",
    "execute in douluo:boss_arena run forceload add -16 -16 32 32",
    "function douluo:gameplay/setup/world_story_npcs",
    "function douluo:gameplay/story/migrate_v14_giants",
])''')
rep('''append_fn("global/second_tick", [
    "function douluo:gameplay/boss/arena_watch",
])''',
    '''append_fn("global/second_tick", [
    "function douluo:gameplay/boss/arena_watch",
])
append_fn("tick", ["function douluo:gameplay/boss/arena_tick"])''')

# help 文案：巨兽 21 格与新的 Boss 战场描述
rep('''    tell("@s", jtext("⑮ 魂兽生态：主世界野外、星斗大森林、猎魂森林、极北之地会自然生成 S 级 3D 精模魂兽并替代原版生物；猎魂令改为召唤真实模型魂兽，击杀掉落魂环。", "white")),''',
    '''    tell("@s", jtext("⑮ 魂兽生态：主世界野外、星斗大森林、猎魂森林、落日森林、极北之地会高频自然生成带真实碰撞体积的 S 级 3D 精模魂兽并替代原版生物；星斗等森林中非常密集。猎魂令可额外召唤魂兽，击杀掉落魂环。", "white")),
    tell("@s", jtext("⑯ 中心湖帝皇：泰坦巨猿与天青牛蟒常驻星斗大森林中心湖，本体模型高约 21 格；靠近 22 格内即可对话/挑战。", "gold")),''')

# pack.mcmeta 版本
rep('"pack": {"pack_format": 15, "description": "斗罗大陆 v13 玩法数据包（常驻NPC/Boss战场/魂兽生态/等级上限/修为/修复九环Bug）"}',
    '"pack": {"pack_format": 15, "description": "斗罗大陆 v15 玩法数据包（G键武魂变身/手持武魂/21格巨兽/Boss战场状态机/高密度魂兽）"}')

P.write_text(text, encoding="utf-8")
print("dl_extra.py patched v15")