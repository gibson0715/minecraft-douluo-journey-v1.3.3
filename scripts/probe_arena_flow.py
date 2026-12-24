# -*- coding: utf-8 -*-
"""探针：真实走一遍 boss_arena 比比东流程：arena_enter → spawn boss → boss 施法 + 六翼天使技能，期间统计各类 display 数量与 CMD。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_arena_flow.log"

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


def send(cmd, wait=0.25):
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as ex:
        print("stdin err", ex)
    time.sleep(wait)


def cnt(label, selector):
    send(f"execute in douluo:boss_arena store result score #cnt dl_probe if entity {selector}", 0.15)
    send("scoreboard players get #cnt dl_probe", 0.15)
    print(f"@@CNT {label}", flush=True)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item_display]", 0.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 1.0)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.2)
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
    "scoreboard players set Bot dl_cd_skill1 0",
    "scoreboard players set Bot dl_cd_skill2 0",
    "scoreboard players set #arena dl_arena_busy 0",
]:
    send(cmd, 0.08)
time.sleep(2.0)
print(">>> ARENA ENTER", flush=True)
send("execute as Bot at @s run function douluo:gameplay/boss/arena_enter_bi_dong", 0.5)
time.sleep(5.0)
cnt("total_display_after_enter", "@e[type=minecraft:item_display]")
cnt("boss_model", "@e[type=minecraft:item_display,tag=dl_boss_model]")
send("execute in douluo:boss_arena run data get entity @e[type=ravager,limit=1] Pos", 0.3)
send("execute in douluo:boss_arena run tp Bot 0.5 26 10.5", 0.3)
# 让 bot 用六翼天使技能 1 / 2，同时 boss 应开始施法
for i in range(14):
    time.sleep(2.5)
    if i == 1:
        print(">>> BOT CAST 1", flush=True)
        send("execute as Bot at @s run function douluo:gameplay/skills/cast_1", 0.3)
    if i == 4:
        print(">>> BOT CAST 2", flush=True)
        send("execute as Bot at @s run function douluo:gameplay/skills/cast_2", 0.3)
    cnt(f"round{i}_fx", "@e[type=minecraft:item_display,tag=dl_mod_fx]")
    cnt(f"round{i}_bossfx", "@e[type=minecraft:item_display,tag=dl_boss_fx]")
    cnt(f"round{i}_bossmodel", "@e[type=minecraft:item_display,tag=dl_boss_model]")
    cnt(f"round{i}_total", "@e[type=minecraft:item_display]")
    send("execute in douluo:boss_arena positioned 0.5 26 10.5 run data get entity @e[type=minecraft:item_display,limit=1,sort=nearest] item.tag.CustomModelData", 0.2)
send("stop", 0.2)
try:
    p.wait(timeout=90)
except Exception:
    p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ["Can't keep up", "dl-boss", "Executed", "has ", "CustomModelData", "Exception", "Error", "at com.douluo"]):
        print(l[:220])