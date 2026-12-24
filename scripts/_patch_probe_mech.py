# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v131_mech.py")
s = p.read_text(encoding="utf-8")
reps = [
('def attr_max(sel):\n    out = cmd_out(f"attribute {sel} minecraft:generic.max_health get")',
 'def attr_max(sel, dim=None):\n    c = f"attribute {sel} minecraft:generic.max_health get"\n    out = cmd_out((f"execute in {dim} run " if dim else "") + c)'),
('send("execute in minecraft:overworld run tp mp1 -1800 72 540 0 0", 0.5)\nsend("execute in minecraft:overworld run tp mp2 -1790 72 540 0 0", 0.5)',
 'send("scoreboard players set #arena dl_arena_busy 1", 0.3)\nsend("execute in minecraft:overworld run kill @e[tag=dl_boss_fx]", 0.3)\nsend("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", 0.5)\nsend("execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0", 0.5)'),
('send("execute in minecraft:overworld positioned -1770 72 540 run function douluo:gameplay/boss/spawn_tang_hao", 1.0)',
 'send("execute in douluo:boss_arena positioned 0.5 26 0.5 run function douluo:gameplay/boss/spawn_tang_hao", 3.2)'),
('send("execute in minecraft:overworld run tp mp1 -1795 72 540 0 0", 0.5)\ntime.sleep(3.0)',
 'send("execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", 0.5)\ntime.sleep(2.5)'),
('hp2 = attr_max(sel)', 'hp2 = attr_max(sel, "douluo:boss_arena")'),
('check("tanghao_spawned", cmd_out("execute in minecraft:overworld run data get entity " + sel + " Health").find("has") >= 0',
 'check("tanghao_spawned", cmd_out("execute in douluo:boss_arena run data get entity " + sel + " Health").find("has") >= 0'),
('send("execute in minecraft:overworld run tp mp2 9000 200 9000", 0.5)',
 'send("execute in douluo:boss_arena run tp mp2 9000 200 9000", 0.5)'),
('hp_still = attr_max(sel)', 'hp_still = attr_max(sel, "douluo:boss_arena")'),
('send(f"execute in minecraft:overworld run data modify entity {sel} Health set value 50000.0f", 0.6)',
 'send(f"execute in douluo:boss_arena run data modify entity {sel} Health set value 50000.0f", 0.6)'),
('fx_yes = " @@FX_YES" in cmd_out("execute in minecraft:overworld positioned -1775 72 540 if entity @e[tag=dl_boss_fx,distance=..80] run say @@FX_YES", 0.6)',
 'fx_yes = " @@FX_YES" in cmd_out("execute in douluo:boss_arena positioned 0.5 26 8.5 if entity @e[tag=dl_boss_fx,distance=..80] run say @@FX_YES", 0.6)'),
('send(f"execute in minecraft:overworld run data modify entity {sel} Health set value 25000.0f", 0.6)',
 'send(f"execute in douluo:boss_arena run data modify entity {sel} Health set value 25000.0f", 0.6)'),
('check("tanghao_alive_in_enrage", "has" in cmd_out("execute in minecraft:overworld run data get entity " + sel + " Health"))',
 'check("tanghao_alive_in_enrage", "has" in cmd_out("execute in douluo:boss_arena run data get entity " + sel + " Health"))'),
('send("scoreboard players set mp1 dl_tm_fight 1", 0.35)\nsend("scoreboard players set mp1 dl_power 99", 0.25)\nsend("scoreboard players set mp2 dl_power 99", 0.25)\nsend("execute in douluo:tangmen_realm run tp mp1 -45.5 -16 -56.5 90 0", 0.6)\nsend("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\ntime.sleep(1.0)\nsend("execute in douluo:tangmen_realm run kill @e[tag=dl_boss_tangmen_trial]", 0.5)\nsend("execute in douluo:tangmen_realm positioned -56 -16 -56 run function douluo:gameplay/tangmen/spawn_trial_boss", 1.0)',
 'send("scoreboard players set mp1 dl_power 99", 0.25)\nsend("scoreboard players set mp2 dl_power 99", 0.25)\nsend("execute as mp1 in douluo:tangmen_realm run function douluo:gameplay/tangmen/start_trial", 1.2)\nsend("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.5)'),
('send("scoreboard players set mp1 dl_tm_fight 0", 0.3)', 'send("scoreboard players set mp1 dl_tm_fight 0", 0.3)\nsend("scoreboard players set #arena dl_arena_busy 0", 0.3)'),
]
for a, b in reps:
    if a not in s:
        print("MISS:", a[:70])
        continue
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched")