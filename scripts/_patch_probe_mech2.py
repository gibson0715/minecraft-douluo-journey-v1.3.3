# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v131_mech.py")
s = p.read_text(encoding="utf-8")
reps = [
('send("scoreboard players set #arena dl_arena_busy 1", 0.3)',
 'send("scoreboard players set #arena dl_arena_busy 1", 0.3)\nsend("tag mp1 add dl_in_arena", 0.2)\nsend("tag mp2 add dl_in_arena", 0.2)'),
('send("execute as mp1 in douluo:tangmen_realm run function douluo:gameplay/tangmen/start_trial", 1.2)',
 'send("tag mp1 remove dl_in_arena", 0.2)\nsend("tag mp2 remove dl_in_arena", 0.2)\nsend("execute in douluo:boss_arena as mp1 run function douluo:gameplay/tangmen/start_trial", 1.2)'),
]
for a, b in reps:
    if a not in s:
        print("MISS:", a[:70])
        continue
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched2")