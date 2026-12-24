# -*- coding: utf-8 -*-
"""v34 数据包优化补丁：Boss 战场空闲零开销、武魂模型清理每秒一次、剧情扫描每 5 tick 一次。
幂等：再次运行不会再改动文件。原始文件先备份到 work_gameplay/backup/pre_v34_optimization。
"""
import shutil
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAME = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
BAK = ROOT / "work_gameplay" / "backup" / "pre_v34_optimization"

FILES = [
    GAME / "tick.mcfunction",
    GAME / "player" / "extra_tick.mcfunction",
    GAME / "wuhun" / "tick.mcfunction",
    GAME / "boss" / "arena_tick.mcfunction",
]


def backup(p: Path):
    rel = p.relative_to(GAME)
    dst = BAK / rel
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


# 0) 备份
for f in FILES:
    backup(f)

changed = []

# 1) wuhun/tick：移除每 tick 的 9 条全维度清理，迁到 cleanup.mcfunction 每秒执行一次
wt = GAME / "wuhun" / "tick.mcfunction"
lines = wt.read_text(encoding="utf-8").splitlines()
cleanup = [l for l in lines if ("dl_wuhun_model" in l and "execute in " in l)
           or ("dl_sx_model" in l) or ("dl_zhen_model" in l)]
if cleanup:
    keep = [l for l in lines if l not in cleanup]
    write(wt, "\n".join(keep) + "\n")
    write(GAME / "wuhun" / "cleanup.mcfunction", "\n".join(cleanup) + "\n")
    changed.append("wuhun/tick 清理迁出 %d 条" % len(cleanup))

# 2) tick.mcfunction：战场空闲时不调用 arena_tick；每秒调用一次 wuhun/cleanup
tk = GAME / "tick.mcfunction"
t = tk.read_text(encoding="utf-8")
old_arena = "function douluo:gameplay/boss/arena_tick\n"
new_arena = ("execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0\n"
             "execute if score #arena dl_arena_busy matches 1 run function douluo:gameplay/boss/arena_tick\n")
if old_arena in t:
    t = t.replace(old_arena, new_arena, 1)
    changed.append("tick: arena_tick 仅战场占用时执行")
if "function douluo:gameplay/wuhun/cleanup" not in t:
    anchor = "function douluo:gameplay/models_tick\n"
    assert anchor in t
    t = t.replace(anchor, anchor + "execute if score #tick dl_tick matches 10 run function douluo:gameplay/wuhun/cleanup\n", 1)
    changed.append("tick: 每秒调用 wuhun/cleanup")
write(tk, t)

# 3) arena_tick：空闲分支已上移到 tick，移除函数首行重复判断
at = GAME / "boss" / "arena_tick.mcfunction"
a = at.read_text(encoding="utf-8")
first = "execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0\n"
if a.startswith(first):
    write(at, a[len(first):])
    changed.append("arena_tick: 移除重复的空闲分支")

# 4) player/extra_tick：story/scan 每 5 tick 执行一次（0.25s 内必刷新，无感节流）
et = GAME / "player" / "extra_tick.mcfunction"
e = et.read_text(encoding="utf-8")
old_scan = "function douluo:gameplay/story/scan\n"
if old_scan in e:
    new_scan = "".join(
        f"execute if score #tick dl_tick matches {n} run function douluo:gameplay/story/scan\n"
        for n in (1, 6, 11, 16)
    )
    e = e.replace(old_scan, new_scan, 1)
    changed.append("extra_tick: story/scan 改为每 5 tick 一次（4 次/秒，原 20 次/秒）")
write(et, e)

print("changed:", changed if changed else "none (already patched)")