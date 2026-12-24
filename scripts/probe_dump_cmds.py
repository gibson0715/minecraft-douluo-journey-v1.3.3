# -*- coding: utf-8 -*-
"""探针：在 server_test 上用真实 dl_trigger 41..44 放六翼天使 4 个魂技，逐 tick 级 dump 新生成的 item_display 的 CMD / tags / pos。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_dump_cmds.log"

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
while time.time() - start < 260 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.25):
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as ex:
        print("stdin err", ex)
    time.sleep(wait)


def mark(label):
    send(f"say @@MARK {label}", 0.15)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item_display]", 0.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 1.0)
send("execute in douluo:boss_arena positioned 0.5 26 10.5 run player Bot spawn", 1.5)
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
]:
    send(cmd, 0.08)
time.sleep(2.0)
send("execute in douluo:boss_arena run tp Bot 0.5 26 10.5", 0.3)
send("execute in douluo:boss_arena run tp Bot 0.5 26 10.5 0 0", 0.3)
time.sleep(0.5)

for trig in (41, 42, 43, 44):
    for s in (1, 2, 3, 4):
        send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.05)
    send("scoreboard players set Bot dl_mana 218", 0.05)
    mark(f"before_{trig}")
    send(f"scoreboard players set Bot dl_trigger {trig}", 0.3)
    mark(f"t{trig}_tick")
    send("execute in douluo:boss_arena as @e[type=minecraft:item_display] run data get entity @s item.tag.CustomModelData", 0.25)
    send("execute in douluo:boss_arena as @e[type=minecraft:item_display] run data get entity @s Tags", 0.25)
    send("execute in douluo:boss_arena as @e[type=minecraft:item_display] run data get entity @s Pos", 0.25)
    time.sleep(0.6)
    mark(f"t{trig}_late")
    send("execute in douluo:boss_arena as @e[type=minecraft:item_display] run data get entity @s item.tag.CustomModelData", 0.25)
    time.sleep(1.5)

send("stop", 0.2)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode)
cur = ""
for l in lines:
    if "@@MARK" in l:
        cur = l.split("@@MARK")[-1].strip()
        print("\n=== " + cur + " ===", flush=True)
    elif ("has the following entity data" in l) or ("Can't keep up" in l) or ("Exception" in l) or ("at com.douluo" in l):
        print(l[:230], flush=True)