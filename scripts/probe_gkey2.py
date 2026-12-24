# -*- coding: utf-8 -*-
"""v22 探针 B：直接调用 toggle/off 以定位第二次 trigger 31 不生效的根因。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_gkey2.log"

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


def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("gamerule doMobSpawning false")
send("execute in douluo:boss_arena run forceload add -32 -64 0 0", 0.8)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.2)
for cmd in ["scoreboard players set Bot dl_awakened 1", "scoreboard players set Bot dl_wuhun 6",
            "scoreboard players set Bot dl_rings 2", "scoreboard players set Bot dl_ring1 1",
            "scoreboard players set Bot dl_ring2 2", "scoreboard players set Bot dl_power 30",
            "scoreboard players set Bot dl_cap 99", "scoreboard players set Bot dl_joined 1",
            "scoreboard players set Bot dl_trigger 0"]:
    send(cmd, 0.06)
time.sleep(2.0)


def tags(label):
    send(f"say @@{label}", 0.1)
    send("execute as Bot run data get entity @s Tags", 0.1)


send("execute as Bot at @s run trigger dl_trigger set 31", 0.6)
tags("after_ON")
send("execute as Bot if entity @s[tag=dl_wuhun_on] run say CHECK_TAG_YES", 0.2)
send("execute as Bot if score @s dl_awakened matches 1 run say CHECK_AWK_YES", 0.2)
send("execute as Bot run function douluo:gameplay/wuhun/off", 0.4)
tags("after_direct_off")
send("execute as Bot at @s run function douluo:gameplay/wuhun/toggle", 0.4)
tags("after_direct_toggle_1")
send("execute as Bot at @s run function douluo:gameplay/wuhun/toggle", 0.4)
tags("after_direct_toggle_2")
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
    if any(k in l for k in ["@@", "entity data", "CHECK_", "ERROR", "Exception", "Unknown", "Failed", "Couldn"]):
        print(l[:300])