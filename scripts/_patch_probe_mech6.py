# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v131_mech.py")
s = p.read_text(encoding="utf-8")
reps = [
('send("scoreboard players set #arena dl_arena_busy 1", 0.3)',
 'send("scoreboard players set #arena dl_arena_stage 0", 0.2)\nsend("scoreboard players set #arena dl_arena_timer 0", 0.2)\nsend("scoreboard players set #arena dl_arena_busy 1", 0.3)'),
('send("scoreboard players set mp1 dl_power 99", 0.25)\nsend("scoreboard players set mp2 dl_power 99", 0.25)\nsend("execute in douluo:tangmen_realm run tp mp1 -45.5 -16 -56.5 90 0", 0.6)\nsend("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\ntime.sleep(9.0)\nsend_batch(["scoreboard players set mp1 dl_tm_fight 1", "execute in douluo:tangmen_realm positioned -56 -16 -56 run function douluo:gameplay/tangmen/spawn_trial_boss"], 1.4)\ntime.sleep(3.5)',
 'send("scoreboard players set mp1 dl_power 99", 0.25)\nsend("scoreboard players set mp2 dl_power 99", 0.25)\nsend("execute in minecraft:overworld run tp @a[name=mp1] 0.5 100 0.5", 0.6)\nsend("execute in douluo:tangmen_realm run tp @a[name=mp2] -40.5 -16 -56.5 90 0", 0.6)\ntime.sleep(9.0)\nsend("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 1.2)\nsend("execute in douluo:tangmen_realm run tp @a[name=mp2] -40.5 -16 -56.5 90 0", 0.5)\ntime.sleep(3.5)'),
('send("scoreboard players set mp1 dl_tm_fight 0", 0.3)',
 'send("scoreboard players set @a[name=mp1] dl_tm_fight 0", 0.3)'),
]
for a, b in reps:
    if a not in s:
        print("MISS:", a[:80])
        continue
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched6")