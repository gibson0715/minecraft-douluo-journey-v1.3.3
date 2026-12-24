# -*- coding: utf-8 -*-
"""探针：Carpet 假人在 Boss 战场施放六翼天使第四魂技（真身），随后停服，读档转储 arena 实体看究竟生成了什么。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_cast4.log"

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
print("server started in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.5):
    print(">>>", cmd, flush=True)
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as ex:
        print("stdin err", ex)
    time.sleep(wait)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 32 32", 1.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.6)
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
    "scoreboard players set Bot dl_cd_skill4 0",
]:
    send(cmd, 0.1)

t0 = time.time()
send("execute as Bot at @s run function douluo:gameplay/skills/cast_4", 0.2)
# 等服务器恢复响应（探测：发一个 say 看它何时打印）
send("say probe_marker_after_cast4", 0.2)
while time.time() - t0 < 90 and not any("probe_marker_after_cast4" in l for l in lines):
    time.sleep(0.5)
print("cast4 processed in", round(time.time() - t0, 1), "s", flush=True)
time.sleep(1.5)

send("execute in douluo:boss_arena store result score #cnt dl_probe if entity @e[type=minecraft:item_display]", 0.6)
send("scoreboard players get #cnt dl_probe", 0.4)
send("execute in douluo:boss_arena run execute if entity @e[type=minecraft:item_display,tag=dl_boss_model] run say probe_bossmodel", 0.4)
send("data get entity Bot Pos", 0.4)

# 直接停服（不清理 arena），读档看实体
send("stop", 1.0)
try:
    p.wait(timeout=90)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== key lines =====")
for l in lines:
    if any(k in l for k in ["probe_", "has ", "Test", "Can't keep up", "Executed", "Bot", "Killed", "count"]):
        print(l[:240])