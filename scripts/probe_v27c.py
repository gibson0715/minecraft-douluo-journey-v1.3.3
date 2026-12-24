# -*- coding: utf-8 -*-
"""v27c 诊断：第4环 88000 年吸收链路的中间计分板 + 越级退回物品出现时机"""
import threading
import time
import subprocess
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v27c.log"

p = subprocess.Popen([JAVA, "-Ddouluo.boss.debug=true", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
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
time.sleep(6.0)


def send(cmd, wait=0.2):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def sc(tag, target, obj):
    send(f"say @@V {tag}", 0.06)
    send(f"scoreboard players get {target} {obj}", 0.15)


send("gamerule doMobSpawning false", 0.2)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.3)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.4)
send("scoreboard players set Bot dl_power 100", 0.1)
send("scoreboard players set Bot dl_awakened 1", 0.1)
send("scoreboard players set Bot dl_wuhun 6", 0.1)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ringyr{i} 0", 0.03)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.03)
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.03)
send("scoreboard players set Bot dl_rings 3", 0.08)
for i in (1, 2, 3):
    send(f"scoreboard players set Bot dl_ring{i} {i}", 0.05)
    send(f"scoreboard players set Bot dl_ringyr{i} {i * 100}", 0.05)
    send(f"scoreboard players set Bot dl_ringsp{i} {i}", 0.05)

# ---- A：第4环 88000 年（万年） ----
send("execute in douluo:boss_arena run kill @e[type=minecraft:snowball]", 0.1)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.1)
send('execute in douluo:boss_arena run summon minecraft:snowball 0.5 26 1.5 {Item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2104,dl_year:88000,dl_sp:17}}}', 0.25)
send("execute as Bot at @s run function douluo:gameplay/items/right_click", 0.6)
sc("A_cmd", "#cmd", "dl_tmp")
sc("A_ring_yr", "#ring_yr", "dl_tmp")
sc("A_ring_sp", "#ring_sp", "dl_tmp")
sc("A_need", "#need", "dl_tmp")
sc("A_slot", "#slot", "dl_tmp")
sc("A_tmpq", "Bot", "dl_tmp_q")
sc("A_power", "Bot", "dl_power")
sc("A_rings", "Bot", "dl_rings")
sc("A_ring4", "Bot", "dl_ring4")
sc("A_yr4", "Bot", "dl_ringyr4")
sc("A_sp4", "Bot", "dl_ringsp4")
send("say @@A_ITEMS", 0.05)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item", 0.3)

# ---- B：越级退回物品时机（第1环 50000 年） ----
send("scoreboard players set Bot dl_rings 0", 0.08)
for i in (1, 2, 3):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.04)
    send(f"scoreboard players set Bot dl_ringyr{i} 0", 0.04)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.04)
send("execute in douluo:boss_arena run kill @e[type=minecraft:snowball]", 0.1)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.1)
send('execute in douluo:boss_arena run summon minecraft:snowball 0.5 26 1.5 {Item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2104,dl_year:50000,dl_sp:2}}}', 0.25)
send("execute as Bot at @s run function douluo:gameplay/items/right_click", 0.25)
send("say @@B_T1", 0.02)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item", 0.3)
send("say @@B_T2", 0.02)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item", 0.3)
send("execute in douluo:boss_arena store result score #c dl_probe if entity @e[type=minecraft:item]", 0.1)
send("scoreboard players get #c dl_probe", 0.2)
time.sleep(2.0)
send("say @@B_T3", 0.02)
send("execute in douluo:boss_arena store result score #c dl_probe if entity @e[type=minecraft:item]", 0.1)
send("scoreboard players get #c dl_probe", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item,limit=1,sort=nearest] Item", 0.3)
send("execute in douluo:boss_arena run data get entity Bot Pos", 0.2)
send("stop", 0.5)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()

for l in lines:
    if "@@V " in l or "@@A_" in l or "@@B_" in l:
        print(l.split("]: ", 1)[-1][:120] if len(l) < 200 else l[:200])
    elif "has " in l and "[" in l or "has the following entity data" in l:
        print("   " + l.split("]: ", 1)[-1][:400])