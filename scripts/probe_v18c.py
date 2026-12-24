# -*- coding: utf-8 -*-
"""v18C 探针（forceload 版）：验证 spawn_bi_dong 用新模型 4016 + 残渣清扫生效。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v18c.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []


def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()


threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 200 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.6):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("gamerule doMobSpawning false", 0.2)
# 强制加载 boss_arena 区域（chunk -2..1, -3..1 覆盖残渣点与出生点）
send("execute in douluo:boss_arena run forceload add -32 -48 16 16", 1.0)
# 1) 比比东 Boss：新模型 4016
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run function douluo:gameplay/boss/spawn_bi_dong", 0.6)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong,limit=1] item.tag.CustomModelData", 0.6)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,tag=dl_boss_bi_dong,limit=1] Health", 0.6)
# 2) 再造 4 个“残渣”仿真实存档残留
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run summon minecraft:item_display ~ ~ ~ {Tags:[\"dl_boss_fx\",\"dl_orphan_probe\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:5724}}}", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run summon minecraft:item_display ~ ~ ~ {Tags:[\"dl_mod_fx\",\"dl_orphan_probe\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:5751}}}", 0.4)
send("execute in douluo:boss_arena positioned -54 26 -18 run summon minecraft:magma_cube ~ ~ ~ {Tags:[\"dl_boss\",\"dl_boss_orion_probe\",\"dl_orphan_probe\"],Size:4}", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run execute if entity @e[tag=dl_orphan_probe] run say probe_before_has_orphans", 0.5)
send("execute in douluo:boss_arena run scoreboard players get #arena dl_arena_busy", 0.4)
# 3) 等清扫（second_tick 每秒 / Java sweepOrphans 每 20 tick）
time.sleep(5.0)
send("execute in douluo:boss_arena run execute if entity @e[tag=dl_orphan_probe] run say probe_after_still_has_orphans", 0.5)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong,limit=1] item.tag.CustomModelData", 0.5)
# 4) 收尾
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run forceload remove all", 0.3)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["probe_", "has the following entity data", "CustomModelData", "Couldn't load", "Failed to load",
        "Parsing error", "ERROR", "Exception", "Done (", "Killed", "No entity was found", "Scoreboard",
        "Executed"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:300])