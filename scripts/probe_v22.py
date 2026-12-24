# -*- coding: utf-8 -*-
"""v21 探针：1.8.3 魂环从头顶冒出 → 自上而下落到脚底 → 绕脚旋转 的数值验证。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v22.log"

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
while time.time() - start < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.15):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def dump(tag):
    send(f"data get entity @e[type=minecraft:item_display,tag=dl_soul_ring,tag={tag},limit=1] Pos" if False else
         f"data get entity @e[type=minecraft:item_display,tag=dl_soul_ring,limit=1,sort=arbitrary] Pos", 0)
    # 精确按槽位查询（选择器不能重复 tag，改用 nbt 不可行 → 用标签匹配器）
    send(f"execute in douluo:boss_arena if entity @e[type=minecraft:item_display,tag={tag}] run say {tag}_EXISTS", 0)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena run forceload add -32 -64 0 0", 0.8)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_soul_ring]", 0.3)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.2)
for cmd in ["scoreboard players set Bot dl_awakened 1", "scoreboard players set Bot dl_wuhun 6",
            "scoreboard players set Bot dl_rings 3", "scoreboard players set Bot dl_ring1 5",
            "scoreboard players set Bot dl_ring2 4", "scoreboard players set Bot dl_ring3 3",
            "scoreboard players set Bot dl_power 99", "scoreboard players set Bot dl_cap 99",
            "scoreboard players set Bot dl_joined 1", "scoreboard players set Bot dl_trigger 0"]:
    send(cmd, 0.06)
time.sleep(3.0)
send("tag Bot add dl_wuhun_on", 0.05)
print(">>> sampling Pos / Rotation (slot_1=十万年, slot_2=万年, slot_3=千年) ...", flush=True)
for k in range(10):
    send(f"say T{k}", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_1,limit=1] Pos", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_2,limit=1] Pos", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_3,limit=1] Pos", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_1,limit=1] Rotation", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_1,limit=1] transformation.scale", 0)
    time.sleep(0.22)
time.sleep(1.8)
for k in range(2):
    send(f"say S{k}", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_1,limit=1] Pos", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_2,limit=1] Pos", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_3,limit=1] Pos", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_1,limit=1] Rotation", 0)
    send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring_slot_1,limit=1] transformation.scale", 0)
    time.sleep(0.7)
send("tag Bot remove dl_wuhun_on", 0.6)
send("player Bot kill", 0.3)

send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== timeline =====", flush=True)
for l in lines:
    if any(k in l for k in ["say T", "Item Display has the following", "has the following entity data", "Bot has the following"]):
        print(l[:200])



