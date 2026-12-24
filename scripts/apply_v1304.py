# -*- coding: utf-8 -*-
"""V1.3.0 卡顿优化：second_tick 的整维度清理与 NPC 兜底 ensure 改为每 5 秒一次（共享 #v1304_slow 计数）。"""
from pathlib import Path

p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\global\second_tick.mcfunction")
lines = p.read_text(encoding="utf-8").splitlines()
out = []
gate = "if score #v1304_slow dl_tick matches 1"
inserted = False
for line in lines:
    if line == "scoreboard players set #tick dl_tick 0" and not inserted:
        out.append(line)
        out.append("# v1304 perf：慢速维护计数，计数器为 1 的秒（每 5 秒一次）才执行整维度清理与 NPC ensure")
        out.append("scoreboard players add #v1304_slow dl_tick 1")
        out.append("execute if score #v1304_slow dl_tick matches 6.. run scoreboard players set #v1304_slow dl_tick 1")
        inserted = True
        continue
    if line.startswith("execute if score #arena dl_arena_busy matches 0 in douluo:boss_arena run kill "):
        out.append("execute " + gate + " " + line[len("execute "):])
    elif line.startswith("execute in douluo:boss_arena run kill @e[type=minecraft:magma_cube,tag=!dl_boss]") \
            or line.startswith("execute in minecraft:overworld positioned 1984 75 430 run kill @e[type=minecraft:magma_cube") \
            or line.startswith("execute in douluo:slaughter_city run kill @e[type=minecraft:magma_cube"):
        out.append("execute " + gate + " " + line[len("execute "):])
    elif line.startswith("execute as @a at @s ") and (
            "run function douluo:gameplay/story/ensure_" in line
            or "run function douluo:gameplay/tangmen/ensure_" in line):
        out.append("execute " + gate + " " + line[len("execute "):])
    else:
        out.append(line)
p.write_text("\n".join(out) + "\n", encoding="utf-8")
print("lines:", len(out))
for l in out:
    if "v1304_slow" in l or "kill @e[type=minecraft:magma_cube" in l:
        print(l[:150])