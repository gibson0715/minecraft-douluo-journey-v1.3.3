# -*- coding: utf-8 -*-
"""探针：假人施放指定六翼天使魂技后立即停服，存档转储（由调用方随后 dump）。
用法: python probe_castN.py <skill:1|2|3|4>"""
import subprocess, threading, time, sys
from pathlib import Path

SKILL = sys.argv[1] if len(sys.argv) > 1 else "1"
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / f"probe_cast{SKILL}_stop.log"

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
print("server started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.4):
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as ex:
        print("stdin err", ex)
    time.sleep(wait)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 32 32", 1.2)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item_display]", 0.5)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.2)
for cmd in [
    "scoreboard players set Bot dl_awakened 1",
    "scoreboard players set Bot dl_wuhun 6",
    "scoreboard players set Bot dl_rings 9",
    "scoreboard players set Bot dl_power 99",
    "scoreboard players set Bot dl_cap 99",
    "scoreboard players set Bot dl_realm 9",
    "scoreboard players set Bot dl_mana 218",
    "scoreboard players set Bot dl_mana_max 218",
    "scoreboard players set Bot dl_joined 1",
    "scoreboard players set Bot dl_trigger 0",
    f"scoreboard players set Bot dl_cd_skill{SKILL} 0",
]:
    send(cmd, 0.1)

# 先等服务器把 forceload 的卡顿消化掉
time.sleep(4.0)
print(">>> CAST", SKILL, flush=True)
send(f"execute as Bot at @s run function douluo:gameplay/skills/cast_{SKILL}", 0.35)
send("stop", 0.2)
try:
    p.wait(timeout=90)
except Exception:
    p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ["Executed", "Can't keep up", "logged in", "Stopping server", "Stopping the server"]):
        print(l[:200])