# -*- coding: utf-8 -*-
"""v24 探针 A（史莱姆分裂对照组，仅测 SlimeEntityMixin）：用 server_test 原世界即可。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v24a.log"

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
while time.time() - start < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def count(tag, selector):
    send("say @@COUNT " + tag)
    send("scoreboard players set #c dl_probe -1", 0.1)
    send("execute store result score #c dl_probe if entity " + selector, 0.15)
    send("scoreboard players get #c dl_probe", 0.2)


time.sleep(8.0)
send("say @@A2_START")
send("gamerule doMobSpawning false", 0.3)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("forceload add 0 0 63 63", 5.0)
count("A2_SLIME_GLOBAL_BEFORE", "@e[type=minecraft:slime]")
send('summon minecraft:slime 28.0 200.0 28.0 {Size:4,NoAI:1b,NoGravity:1b,Tags:["dl_probe"]}', 0.4)
send('summon minecraft:slime 46.0 200.0 28.0 {Size:4,NoAI:1b,NoGravity:1b}', 0.4)
time.sleep(0.5)
count("A2_BOX_TAGGED_BEFORE", "@e[type=minecraft:slime,x=24,y=40,z=24,dx=10,dy=180,dz=10]")
count("A2_BOX_PLAIN_BEFORE", "@e[type=minecraft:slime,x=40,y=40,z=24,dx=12,dy=180,dz=12]")
send("execute as @e[type=minecraft:slime,tag=dl_probe] run damage @s 10000 minecraft:generic", 0.3)
send("execute as @e[type=minecraft:slime,x=46,y=200,z=28,distance=..2] run damage @s 10000 minecraft:generic", 0.3)
time.sleep(3.5)  # 死亡动画 20 tick 后才 remove(KILLED) → 分裂子史莱姆落地
count("A2_GLOBAL_AFTER", "@e[type=minecraft:slime]")
count("A2_TAG_LEFT", "@e[type=minecraft:slime,tag=dl_probe]")
count("A2_BOX_TAGGED_AFTER", "@e[type=minecraft:slime,x=24,y=40,z=24,dx=10,dy=180,dz=10]")
count("A2_BOX_PLAIN_AFTER", "@e[type=minecraft:slime,x=40,y=40,z=24,dx=12,dy=180,dz=12]")
send("say @@A2_DONE")
send("forceload remove 0 0 63 63", 0.3)
send("stop", 1.0)
try:
    p.wait(timeout=90)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)
pat = re.compile(r"@@|has -?\d+ \[dl_probe\]|Summoned|Applied|Marked|Unmarked", re.I)
for l in lines:
    if pat.search(l):
        print(l[:300])