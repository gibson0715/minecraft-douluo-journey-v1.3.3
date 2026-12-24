# -*- coding: utf-8 -*-
p = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\global\second_tick.mcfunction"
s = open(p, encoding="utf-8").read()
if "v132_perf" not in s:
    old = "function douluo:gameplay/ring/passive_tick\n"
    new = ("# v132_perf：二级节流计数（每 2 秒一次，用于地点检测等非实时逻辑）\n"
           "scoreboard players add #v132_p2 dl_tick 1\n"
           "execute if score #v132_p2 dl_tick matches 3.. run scoreboard players set #v132_p2 dl_tick 1\n"
           "function douluo:gameplay/ring/passive_tick\n")
    assert old in s
    s = s.replace(old, new, 1)
    old = "execute as @a at @s run function douluo:gameplay/visit/check\n"
    assert old in s
    s = s.replace(old, "execute if score #v132_p2 dl_tick matches 1 as @a at @s run function douluo:gameplay/visit/check\n", 1)
    old = "execute as @a[scores={dl_rings=1..}] run function douluo:gameplay/player/fix_illegal_rings\n"
    assert old in s
    s = s.replace(old, "# v132_perf：非法魂环校验不涉及战斗时序，并入 5 秒慢速维护\n"
                     "execute if score #v1304_slow dl_tick matches 1 as @a[scores={dl_rings=1..}] run function douluo:gameplay/player/fix_illegal_rings\n", 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("second_tick perf patched")
else:
    print("already patched")
