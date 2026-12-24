# -*- coding: utf-8 -*-
"""v23f 探针：星斗中心湖假人 Bot 实测 SoulBeastManager 是否生成魂兽；以及手动 /douluo_beast spawn 是否正常挂模型。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v23f.log"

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


def send(cmd, wait=0.3):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


time.sleep(8.0)
send("gamerule doMobSpawning false", 0.3)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)
send("scoreboard objectives add dl_probe dummy", 0.2)

send("say @@F_START", 0.1)
send("execute in minecraft:overworld if biome 1984 70 430 douluo:xingdou_lake run say @@F_BIOME_LAKE", 0.15)
send("execute in minecraft:overworld if biome 1984 70 430 douluo:xingdou_forest run say @@F_BIOME_FOREST", 0.15)
send("execute in minecraft:overworld if biome 1984 70 430 minecraft:plains run say @@F_BIOME_PLAINS", 0.15)
send("execute in minecraft:overworld if biome 1984 70 430 minecraft:ocean run say @@F_BIOME_OCEAN", 0.15)
send("execute in minecraft:overworld positioned 1984 76 430 run player Bot spawn", 2.5)
send("execute in minecraft:overworld if entity Bot run say @@F_BOT_OK", 0.1)
send("data get entity Bot Pos", 0.15)
send("data get entity Bot Dimension", 0.15)
send("data get entity Bot Tags", 0.15)
send("say @@F_WAIT_12S", 12.0)
send("execute in minecraft:overworld store result score #beasts dl_probe if entity @e[tag=dl_soulbeast]", 0.15)
send("scoreboard players get #beasts dl_probe", 0.15)
send("execute in minecraft:overworld store result score #models dl_probe if entity @e[tag=dl_soulbeast_model]", 0.15)
send("scoreboard players get #models dl_probe", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Invisible", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] CustomName", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].id", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].Tags", 0.15)

# 手动生成一只 1 阶魂兽在 Bot 脚下，看成功反馈与挂载
send("say @@F_MANUAL", 0.1)
send("execute as Bot at @s run douluo_beast spawn mandala_snake", 0.4)
send("execute in minecraft:overworld store result score #beasts2 dl_probe if entity @e[tag=dl_soulbeast]", 0.15)
send("scoreboard players get #beasts2 dl_probe", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast_summoned,limit=1] Passengers[0].Tags", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast_summoned,limit=1] Pos", 0.15)

# 再试一个野外原版群系（世界出生点附近）
send("say @@F_WORLDSPAWN", 0.1)
send("player Bot kill", 0.3)
send("execute in minecraft:overworld positioned -1822 70 542 run player Bot spawn", 2.5)
send("execute in minecraft:overworld run data get entity Bot Pos", 0.15)
send("say @@F_WAIT2_8S", 8.0)
send("execute in minecraft:overworld store result score #beasts3 dl_probe if entity @e[tag=dl_soulbeast]", 0.15)
send("scoreboard players get #beasts3 dl_probe", 0.15)
send("say @@F_DONE", 0.2)

send("player Bot kill", 0.3)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
on = False
for l in lines:
    if "@@F_START" in l:
        on = True
    if on:
        print(l[:320])