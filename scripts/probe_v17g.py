# -*- coding: utf-8 -*-
"""v17G：启动→等 Done+12s→控制台直接数存档里比比东模型数量与 v17 计数器→停服→扫存档。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"

log = SRV / "probe_v17g.log"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []


def reader():
    with open(log, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()


threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - t0, 1), flush=True)
time.sleep(12)
cmds = [
    "scoreboard players get #v17_dedupe dl_tick",
    "forceload query",
    "execute in minecraft:overworld store result score #m dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong]",
    "scoreboard players get #m dl_dbg",
    "execute in minecraft:overworld store result score #n dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model]",
    "scoreboard players get #n dl_dbg",
    "execute in minecraft:overworld store result score #k dl_dbg if entity @e[type=minecraft:marker,tag=dl_story_npc]",
    "scoreboard players get #k dl_dbg",
]
for c in cmds:
    p.stdin.write(c + "\n")
    p.stdin.flush()
    time.sleep(0.4)
p.stdin.write("stop\n")
p.stdin.flush()
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
idx = None
for i, l in enumerate(lines):
    if "scoreboard players get #v17_dedupe" in l:
        idx = i
        break
print("---- log window ----")
for l in lines[(idx or 0):(idx or 0) + 40]:
    print("  ", l[:300])