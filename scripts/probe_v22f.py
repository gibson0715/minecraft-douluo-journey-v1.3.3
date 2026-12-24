# -*- coding: utf-8 -*-
"""v22 探针 F：Boss 载体存活 / 受伤后去向排查。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v22f.log"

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
send("scoreboard players set #arena dl_arena_busy 0", 0.1)
send("scoreboard players set #arena dl_arena_stage 0", 0.1)
send("execute in douluo:boss_arena run forceload add -32 -64 0 0", 0.8)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.2)
for cmd in ["scoreboard players set Bot dl_awakened 1", "scoreboard players set Bot dl_wuhun 6",
            "scoreboard players set Bot dl_ring1 1", "scoreboard players set Bot dl_power 30",
            "scoreboard players set Bot dl_cap 99", "scoreboard players set Bot dl_joined 1",
            "scoreboard players set Bot dl_trigger 0"]:
    send(cmd, 0.05)
time.sleep(2.0)
SUMMON = "execute in douluo:boss_arena positioned -21.5 26 -54 run summon minecraft:ravager ~ ~ ~ {Attributes:[{Name:\"minecraft:generic.max_health\",Base:920.0d},{Name:\"minecraft:generic.knockback_resistance\",Base:0.7d}],Health:920.0f,CustomName:'{\"text\":\"bi_dong_test\",\"italic\":false}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,Tags:[\"dl_boss\",\"dl_boss_bi_dong\"]}"
send("say @@S1_no_damage", 0.1)
send(SUMMON, 0.3)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Health", 0.2)
time.sleep(1.0)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Health", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Pos", 0.2)
send("say @@S2_generic_damage", 0.1)
send("execute in douluo:boss_arena run damage @e[type=minecraft:ravager,limit=1] 1 minecraft:generic", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Health", 0.2)
time.sleep(0.5)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Health", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Pos", 0.2)
send("say @@S3_bot_damage", 0.1)
send("execute in douluo:boss_arena run damage @e[type=minecraft:ravager,limit=1] 1 minecraft:player_attack by Bot", 0.15)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Health", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Pos", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Motion", 0.2)
time.sleep(0.5)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Health", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Pos", 0.2)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,limit=1] Motion", 0.2)
send("execute in douluo:boss_arena run kill @e[type=minecraft:ravager]", 0.2)
send("player Bot kill", 0.3)
send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
show = False
for l in lines:
    if "@@" in l:
        show = True
    if show and any(k in l for k in ["@@", "entity data", "has the following", "ERROR", "Exception", "Unknown", "Failed", "Applied", "No entity", "Summoned"]):
        print(l[:320])