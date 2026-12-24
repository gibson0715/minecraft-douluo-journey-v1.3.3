# -*- coding: utf-8 -*-
"""v22 探针 A：G 键(trigger 31) 开关武魂两次，检查标签与魂环。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_gkey.log"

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


def send(cmd, wait=0.2):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("gamerule doMobSpawning false")
send("execute in douluo:boss_arena run forceload add -32 -64 0 0", 0.8)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item_display,tag=dl_soul_ring]", 0.3)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.2)
for cmd in ["scoreboard players set Bot dl_awakened 1", "scoreboard players set Bot dl_wuhun 6",
            "scoreboard players set Bot dl_rings 2", "scoreboard players set Bot dl_ring1 1",
            "scoreboard players set Bot dl_ring2 2", "scoreboard players set Bot dl_power 30",
            "scoreboard players set Bot dl_cap 99", "scoreboard players set Bot dl_joined 1",
            "scoreboard players set Bot dl_trigger 0", "effect give Bot minecraft:night_vision 999 0 true"]:
    send(cmd, 0.06)
time.sleep(2.5)


def state(label):
    send(f"say ===STATE {label}===", 0.05)
    send("execute as Bot run data get entity @s Tags", 0)
    send("execute in douluo:boss_arena run execute store result score #tmp dl_tick run execute if entity @e[type=minecraft:item_display,tag=dl_soul_ring]", 0)
    send("execute in douluo:boss_arena run say ring_entities_check_done", 0)
    send("tag Bot", 0)
    send("scoreboard players get Bot dl_trigger", 0)


state("initial")
send("execute as Bot at @s run trigger dl_trigger set 31", 0.5)
time.sleep(0.5)
state("after_first_trigger31")
send("execute as Bot at @s run trigger dl_trigger set 31", 0.5)
time.sleep(0.5)
state("after_second_trigger31")
time.sleep(1.0)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_soul_ring,limit=1] Pos", 0.3)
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
    if any(k in l for k in ["===STATE", "Tags", "has the following", "ring_entities", "dl_wuhun_on", "已收回", "武 魂", "Trigger", "dl_trigger"]):
        print(l[:260])