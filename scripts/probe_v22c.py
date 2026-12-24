# -*- coding: utf-8 -*-
"""v22 探针 C：G 键 toggle 路径分段定位（trigger 命令 / 直接函数 / score 查询）+ Boss 载体击退。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v22c.log"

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
send("execute in douluo:boss_arena run forceload add -32 -64 0 0", 0.8)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.2)
for cmd in ["scoreboard players set Bot dl_awakened 1", "scoreboard players set Bot dl_wuhun 6",
            "scoreboard players set Bot dl_rings 2", "scoreboard players set Bot dl_ring1 1",
            "scoreboard players set Bot dl_ring2 2", "scoreboard players set Bot dl_power 30",
            "scoreboard players set Bot dl_cap 99", "scoreboard players set Bot dl_joined 1",
            "scoreboard players set Bot dl_trigger 0"]:
    send(cmd, 0.05)
time.sleep(2.2)

send("say @@A_direct_toggle_on", 0.1)
send("execute as Bot at @s run function douluo:gameplay/wuhun/toggle", 0.5)
send("execute as Bot if entity @s[tag=dl_wuhun_on] run say RR_DIRECT_ON_YES", 0.15)
send("say @@B_direct_toggle_off", 0.1)
send("execute as Bot at @s run function douluo:gameplay/wuhun/toggle", 0.5)
send("execute as Bot unless entity @s[tag=dl_wuhun_on] run say RR_DIRECT_OFF_GONE", 0.15)
send("say @@C_trigger_path", 0.1)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.08)
send("scoreboard players get Bot dl_trigger", 0.12)
time.sleep(0.6)
send("scoreboard players get Bot dl_trigger", 0.1)
send("execute as Bot if entity @s[tag=dl_wuhun_on] run say RR_TRIGGER_ON_YES", 0.15)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.6)
send("execute as Bot unless entity @s[tag=dl_wuhun_on] run say RR_TRIGGER_OFF_GONE", 0.15)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.6)
send("execute as Bot if entity @s[tag=dl_wuhun_on] run say RR_TRIGGER_ON3_YES", 0.15)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.6)
send("execute as Bot unless entity @s[tag=dl_wuhun_on] run say RR_TRIGGER_OFF4_GONE", 0.15)
send("say @@D_boss", 0.1)
send("execute in douluo:boss_arena as Bot at @s run function douluo:gameplay/boss/do_bi_dong", 0.8)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] Motion", 0.15)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] Pos", 0.15)
send("execute in douluo:boss_arena as Bot at @s run tp @s -24 26 -54", 0.3)
send("execute in douluo:boss_arena run damage @e[tag=dl_boss_bi_dong,limit=1,distance=..30] 1 minecraft:player_attack by Bot", 0.15)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1,distance=..30] Motion", 0.15)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1,distance=..30] Pos", 0.15)

send("player Bot kill", 0.3)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_bi_dong]", 0.15)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_bi_dong]", 0.15)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_bi_dong]", 0.15)
send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
for l in lines:
    if any(k in l for k in ["@@", "RR_", "entity data", "ERROR", "Exception", "Unknown", "Failed", "has the following", "Triggered", "has value", "score", "Applied"]):
        print(l[:300])