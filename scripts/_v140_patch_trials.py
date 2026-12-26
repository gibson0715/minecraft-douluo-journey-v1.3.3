# -*- coding: utf-8 -*-
"""V1.4.0 增补：六神试炼战斗深度（三阶段机制 / 随从 / 气场压制）+ 清理钩子。

只新增与最小侵入式追加，不改动既有 step/pass 逻辑：
1. god/trial_boss_phase.mcfunction  —— 每 tick 按 BOSS 血量推进阶段
2. god/<trial>_phase2|3.mcfunction  —— 各试炼阶段演出与随从
3. god/trial_adds_clean.mcfunction   —— 随从与阶段标记清理
4. god/tick.mcfunction 追加一行调用
5. dungeon/exit_god_realm.mcfunction 追加一行清理
"""
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133\datapack\douluo_gameplay\data\douluo\functions\gameplay")
GOD = ROOT / "god"
GOD.mkdir(parents=True, exist_ok=True)

SITES = {
    2: ("asura", "修罗剑冢", -48, -16, "dark_red"),
    3: ("angel", "天使圣殿", 48, -16, "gold"),
    4: ("rakshasa", "罗刹魔殿", -30, 42, "dark_purple"),
}
ADDS = {
    2: ("minecraft:vindicator", "修罗剑侍", 340, 14, 0.34),
    3: ("minecraft:vex", "堕天使羽卫", 260, 11, 0.40),
    4: ("minecraft:wither_skeleton", "罗刹魔仆", 300, 13, 0.32),
}
LINES = {
    2: ("剑冢四壁轰然共鸣，修罗剑侍自碑影中踏出！", "剑气凝为实质——修罗剑影进入狂剑阶段！"),
    3: ("圣火四散成羽，堕天使羽卫自光中坠下！", "圣光转炽——堕天使幻影展开灭光形态！"),
    4: ("三道魔纹同时崩裂，罗刹魔仆自地缝爬出！", "魔渊沸腾——罗刹魔影进入吞魂形态！"),
}


def summon_add(trial, ox, oz):
    ent, name, hp, dmg, spd = ADDS[trial]
    key, _, cx, cz, color = SITES[trial]
    x, z = cx + ox, cz + oz
    return (
        f'execute in douluo:god_realm run summon {ent} {x}.5 -20.0 {z}.5 '
        '{Attributes:[{Name:"minecraft:generic.max_health",Base:' + f'{hp}.0d' + '},'
        '{Name:"minecraft:generic.attack_damage",Base:' + f'{dmg}.0d' + '},'
        '{Name:"minecraft:generic.movement_speed",Base:' + f'{spd}d' + '},'
        '{Name:"minecraft:generic.follow_range",Base:48.0d}],'
        f'Health:{hp}.0f,CustomName:\'{{"text":"{name}","italic":false,"color":"{color}","bold":true}}\','
        'CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",'
        'Tags:["dl_scene_trial_25","dl_gt_add","dl_gt_boss_add"]}'
    )


files = {}

# ---------- 清理 ----------
files["trial_adds_clean.mcfunction"] = "\n".join([
    "tag @s remove dl_gt_p2",
    "tag @s remove dl_gt_p3",
    "execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss_add]",
]) + "\n"

# ---------- 三阶段推进 ----------
body = [
    "# V1.4.0 神位试炼 · 战斗阶段推进（由 god/tick.mcfunction 每 tick 以玩家为执行者调用）",
    "scoreboard players set #gt_hp dl_tmp 0",
    "execute if entity @e[type=!minecraft:player,tag=dl_gt_boss] store result score #gt_hp dl_tmp "
    "run data get entity @e[type=!minecraft:player,tag=dl_gt_boss,limit=1] Health 1",
    "",
    "# 没有 BOSS 时回收残余随从与阶段标记",
    "execute unless entity @e[type=!minecraft:player,tag=dl_gt_boss] run function douluo:gameplay/god/trial_adds_clean",
]
for trial, (key, label, cx, cz, color) in SITES.items():
    body += [
        "",
        f"# ---- {label}（试炼 {trial}）----",
        f"execute if score @s dl_god_trial matches {trial} if score #gt_hp dl_tmp matches 1..8000 "
        f"unless entity @s[tag=dl_gt_p2] run function douluo:gameplay/god/{key}_phase2",
        f"execute if score @s dl_god_trial matches {trial} if score #gt_hp dl_tmp matches 1..4000 "
        f"unless entity @s[tag=dl_gt_p3] run function douluo:gameplay/god/{key}_phase3",
        f"execute if score @s dl_god_trial matches {trial} if score #gt_hp dl_tmp matches 1..4000 "
        f"positioned {cx}.5 -20.0 {cz}.5 if entity @s[distance=13..] "
        f"run title @s actionbar {{\"text\":\"离开{label}气场范围 · 每秒流失魂力\",\"color\":\"red\",\"bold\":true}}",
        f"execute if score @s dl_god_trial matches {trial} if score #gt_hp dl_tmp matches 1..4000 "
        f"positioned {cx}.5 -20.0 {cz}.5 if entity @s[distance=13..] "
        f"run damage @s 3 minecraft:magic",
    ]
files["trial_boss_phase.mcfunction"] = "\n".join(body) + "\n"

# ---------- 各试炼阶段演出 ----------
for trial, (key, label, cx, cz, color) in SITES.items():
    p2, p3 = LINES[trial]
    offs = [(-9, 0), (9, 0), (0, -9), (0, 9)]
    adds2 = [summon_add(trial, ox, oz) for ox, oz in offs]
    adds3 = [summon_add(trial, ox, oz) for ox, oz in [(-7, -7), (7, 7)]]
    files[f"{key}_phase2.mcfunction"] = "\n".join([
        "tag @s add dl_gt_p2",
        *adds2,
        f'playsound minecraft:entity.ravager.roar master @s ~ ~ ~ 1.2 0.8',
        f'particle minecraft:soul_fire_flame {cx}.5 -19.0 {cz}.5 8 1.5 8 0.02 60 normal',
        f'title @s title {{"text":"第 二 阶 段","color":"{color}","bold":true}}',
        f'title @s subtitle {{"text":"{p2}","color":"white"}}',
        "title @s times 6 45 14",
        f'tellraw @s {{"text":"【{label}】{p2}先清除随从，再集中攻击本体。","color":"gold","italic":false}}',
    ]) + "\n"
    files[f"{key}_phase3.mcfunction"] = "\n".join([
        "tag @s add dl_gt_p3",
        *adds3,
        "execute in douluo:god_realm run effect give @e[type=!minecraft:player,tag=dl_gt_boss] "
        "minecraft:speed 999999 1 true",
        "execute in douluo:god_realm run effect give @e[type=!minecraft:player,tag=dl_gt_boss] "
        "minecraft:strength 999999 1 true",
        'playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 1.0 0.7',
        f'particle minecraft:flame {cx}.5 -18.0 {cz}.5 10 2.0 10 0.05 80 normal',
        f'title @s title {{"text":"狂 暴 阶 段","color":"red","bold":true}}',
        f'title @s subtitle {{"text":"{p3}","color":"white"}}',
        "title @s times 6 45 14",
        f'tellraw @s {{"text":"【{label}】{p3} 远离中心 13 格会持续受伤，尽量贴身缠斗。","color":"red","italic":false}}',
    ]) + "\n"

for name, text in files.items():
    (GOD / name).write_text(text, encoding="utf-8", newline="\n")

# ---------- 挂到 tick ----------
tick = GOD / "tick.mcfunction"
s = tick.read_text(encoding="utf-8")
line = ("execute if score @s dl_god_trial matches 2..4 at @s if dimension douluo:god_realm "
        "run function douluo:gameplay/god/trial_boss_phase\n")
if "trial_boss_phase" not in s:
    tick.write_text(s.rstrip("\n") + "\n" + line, encoding="utf-8", newline="\n")

# ---------- 离场清理 ----------
ex = ROOT / "dungeon/exit_god_realm.mcfunction"
s = ex.read_text(encoding="utf-8")
if "dl_gt_boss_add" not in s:
    add = "execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss_add]\n"
    s = s.replace("execute in minecraft:overworld run tp @s", add + "execute in minecraft:overworld run tp @s", 1)
    ex.write_text(s, encoding="utf-8", newline="\n")

print("ok", sorted(files))
