# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v131_mech.py")
s = p.read_text(encoding="utf-8")
reps = [
('send("scoreboard players set #arena dl_arena_busy 1", 0.3)\nsend("tag mp1 add dl_in_arena", 0.2)\nsend("tag mp2 add dl_in_arena", 0.2)\nsend("execute in minecraft:overworld run kill @e[tag=dl_boss_fx]", 0.3)\nsend("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", 0.5)\nsend("execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0", 0.5)',
 'send("scoreboard players set #arena dl_arena_busy 1", 0.3)\nsend("execute in minecraft:overworld run kill @e[tag=dl_boss_fx]", 0.3)\nsend("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_tang_hao]", 0.25)\nsend("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_tang_hao]", 0.25)\nsend_batch(["tag mp1 add dl_in_arena", "execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", "tag mp2 add dl_in_arena", "execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0"], 1.0)'),
('send("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\ntime.sleep(4.5)',
 'send("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\ntime.sleep(9.0)'),
]
for a, b in reps:
    if a not in s:
        print("MISS:", a[:80])
        continue
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched5")