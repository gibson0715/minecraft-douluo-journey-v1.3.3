# -*- coding: utf-8 -*-
"""干净复现用户截图时序：假人在 boss_arena (-25,26,-54) 依次释放 cast_1 / cast_2，
每轮只发 1 条统计命令（避免命令排队噪声），分别统计 dl_mod_fx / 非 dl_mod_fx / 总数 / 最近非fx display 的 CMD。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_watch1.log"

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


def send(cmd, wait=0.5):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def query(selector, label):
    send("scoreboard players set #cnt dl_probe 0", 0.3)
    send(f"execute in douluo:boss_arena store result score #cnt dl_probe if entity {selector}", 0.3)
    send("scoreboard players get #cnt dl_probe", 0.3)


send("gamerule doMobSpawning false", 0.3)
send("execute in douluo:boss_arena run forceload add -64 -96 32 32", 2.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 1.5)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.5)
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
    "scoreboard players set Bot dl_cd_skill3 0",
    "scoreboard players set Bot dl_cd_skill4 0",
]:
    send(cmd, 0.15)
print(">>> settle", flush=True)
time.sleep(6.0)
query("@e[type=minecraft:item_display]", "before")
print(">>> CAST 1", flush=True)
send("execute as Bot at @s run function douluo:gameplay/skills/cast_1", 1.0)
for i in range(6):
    query("@e[type=minecraft:item_display,tag=dl_mod_fx]", f"c1_fx{i}")
    query("@e[type=minecraft:item_display,tag=!dl_mod_fx]", f"c1_nonfx{i}")
    send("execute in douluo:boss_arena positioned -24.5 27 -53.5 run data get entity @e[type=minecraft:item_display,tag=!dl_mod_fx,limit=1,sort=nearest] item.tag.CustomModelData", 0.3)
    time.sleep(1.5)
print(">>> CAST 2", flush=True)
send("execute as Bot at @s run function douluo:gameplay/skills/cast_2", 1.0)
for i in range(6):
    query("@e[type=minecraft:item_display,tag=dl_mod_fx]", f"c2_fx{i}")
    query("@e[type=minecraft:item_display,tag=!dl_mod_fx]", f"c2_nonfx{i}")
    send("execute in douluo:boss_arena positioned -24.5 27 -53.5 run data get entity @e[type=minecraft:item_display,tag=!dl_mod_fx,limit=1,sort=nearest] item.tag.CustomModelData", 0.3)
    time.sleep(1.5)
query("@e[type=minecraft:item_display]", "after")
send("stop", 0.3)
try:
    p.wait(timeout=90)
except Exception:
    p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ["#cnt has", "Executed", "Can't keep up", "CustomModelData", "No entity"]):
        print(l[:200])