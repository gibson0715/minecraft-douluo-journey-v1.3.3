# -*- coding: utf-8 -*-
"""把 dl_extra.py 的 v17 去重块改成：多维度 forceload + tick 40/80/120 三次幂等去重 + 160t 取消 forceload。"""
from pathlib import Path

f = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\dl_extra.py")
t = f.read_text(encoding="utf-8")
start = t.index("_v17_fc = []")
end = t.index("# 已注册 Boss 触发范围写入帮助")
new = '''_v17_fc = []
_v17_dedupe_apply = []
_v17_dedupe_unload = []
for _n in STORY_NPCS:
    _x, _y, _z = _n["pos"]
    _pfx = "" if _n["dim"] == "minecraft:overworld" else f"execute in {_n['dim']} run "
    _v17_fc.append(f"{_pfx}forceload add {int(_x)} {int(_z)}")
    _v17_dedupe_unload.append(f"{_pfx}forceload remove {int(_x)} {int(_z)}")
    _v17_dedupe_apply += dedupe_lines(_n)
fn("story/dedupe_v17_apply", _v17_dedupe_apply)
fn("story/dedupe_v17_unload", _v17_dedupe_unload)
fn("story/dedupe_v17_load", _v17_fc)
append_fn("load", [
    "function douluo:gameplay/story/dedupe_v17_load",
    "scoreboard players set #v17_dedupe dl_tick 0",
])
# v17: 实测 #minecraft:load 里 schedule 不触发，改用 tick 计数器；
# 启动卡顿时强制加载区块的实体区可能还没就绪，所以 40/80/120t 各去重一次（幂等），160t 再取消 forceload。
append_fn("tick", [
    "scoreboard players add #v17_dedupe dl_tick 1",
    "execute if score #v17_dedupe dl_tick matches 40 run function douluo:gameplay/story/dedupe_v17_apply",
    "execute if score #v17_dedupe dl_tick matches 80 run function douluo:gameplay/story/dedupe_v17_apply",
    "execute if score #v17_dedupe dl_tick matches 120 run function douluo:gameplay/story/dedupe_v17_apply",
    "execute if score #v17_dedupe dl_tick matches 160 run function douluo:gameplay/story/dedupe_v17_unload",
])

'''
t = t[:start] + new + t[end:]
f.write_text(t, encoding="utf-8")
print("patched, len", len(t))