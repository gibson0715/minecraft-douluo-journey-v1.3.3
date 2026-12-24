# -*- coding: utf-8 -*-
import io
p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\gen_v130_tangmen.py"
s = open(p, encoding="utf-8").read()
new_garden = open(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\_garden_section.txt", encoding="utf-8").read().strip("\n")
start = s.index("    # ---------- 冰火两仪眼药园（中心 52,52")
end = s.index("    # ---------- 外围森林与山石")
s = s[:start] + new_garden + "\n\n" + s[end:]
# 保护区更新
s = s.replace("        if 28 <= x <= 76 and 28 <= z <= 76:\n            return True", "        if 28 <= x <= 84 and 28 <= z <= 84:\n            return True")
# NPC 坐标
s = s.replace('ensure_npc("dugu_garden", "douluo:tangmen_realm", 62, -16, 56, 7045,', 'ensure_npc("dugu_garden", "douluo:tangmen_realm", 67, -16, 56, 7045,')
s = s.replace('positioned 62 -16 56 unless entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,distance=..8]', 'positioned 67 -16 56 unless entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,distance=..8]')
# 传送点
s = s.replace('"execute in douluo:tangmen_realm run tp @s 36.5 -16.0 52.5 -90 0",\n        "title @s title {\\"text\\":\\"冰 火 两 仪 眼\\"', '"execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0",\n        "title @s title {\\"text\\":\\"冰 火 两 仪 眼\\"')
s = s.replace('"execute in douluo:tangmen_realm run tp @s 40.5 -16.0 52.5 -90 0",\n        "execute in douluo:tangmen_realm positioned 52 -16 41 run function douluo:gameplay/tangmen/spawn_garden_boss"', '"execute in douluo:tangmen_realm run tp @s 40.5 -16.0 56.5 -90 0",\n        "execute in douluo:tangmen_realm positioned 56 -16 44 run function douluo:gameplay/tangmen/spawn_garden_boss"')
s = s.replace('"execute in douluo:tangmen_realm run tp @s 36.5 -16.0 52.5 -90 0",\n    ])', '"execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0",\n    ])')
# default_background 移除
s = s.replace('default_background:0b,background:0,shadow:1b', 'background:0,shadow:1b')
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("spliced, Dugu refs:", s.count("67, -16, 56"), "garden tp:", s.count("38.5 -16.0 56.5"), "boss pos:", s.count("56 -16 44"))