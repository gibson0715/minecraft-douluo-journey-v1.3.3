# -*- coding: utf-8 -*-
"""探针：用 Carpet 假人（真实 ServerPlayerEntity）在 Boss 战场施放六翼天使魂技，
观察 Java 技能特效系统是否生成紫色教皇模型 / 是否造成卡顿。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_angel_fake.log"

# 清理上次可能残留的假人（重启后不会有）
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
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.7):
    print(">>>", cmd, flush=True)
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as ex:
        print("stdin err", ex)
    time.sleep(wait)


def count(tag):
    send("scoreboard objectives add dl_probe dummy", 0.2)
    send("scoreboard players set #cnt dl_probe 0", 0.2)
    send(f"execute in douluo:boss_arena store result score #cnt dl_probe if entity @e[type=minecraft:item_display{tag}]", 0.5)
    send("scoreboard players get #cnt dl_probe", 0.4)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 32 32", 1.0)

# 生成 Carpet 假人并传送到 Boss 战场 (-25 26 -54)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.5)
send("data get entity Bot Pos", 0.5)
send("execute as Bot run data get entity @s Pos", 0.5)

# 初始化假人的斗罗属性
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
    send(cmd, 0.12)

send("execute as Bot at @s run function douluo:gameplay/train/refresh", 0.3)

# 施放第二魂技 cast_2（与用户截图 dl_trigger=42 同路径）
print("=== CAST 2 ===")
count("")  # 施法前 item_display 总数
send("execute as Bot at @s run function douluo:gameplay/skills/cast_2", 0.8)
for i in range(4):
    time.sleep(0.7)
    count(",tag=dl_mod_fx")
    count(",tag=dl_boss_model")
    count("")
send("execute as Bot run scoreboard players get @s dl_cd_skill2", 0.3)

print("=== CAST 1 ===")
send("execute as Bot at @s run function douluo:gameplay/skills/cast_1", 0.8)
for i in range(3):
    time.sleep(0.7)
    count(",tag=dl_mod_fx")
    count("")
send("execute as Bot run scoreboard players get @s dl_cd_skill1", 0.3)

print("=== CAST 4 ===")
send("execute as Bot at @s run function douluo:gameplay/skills/cast_4", 0.8)
for i in range(3):
    time.sleep(0.7)
    count(",tag=dl_mod_fx")
    count("")
send("execute as Bot run scoreboard players get @s dl_cd_skill4", 0.3)

# 收尾
send("player Bot kill", 0.4)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run forceload remove all", 0.3)
send("stop", 1.0)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["has the following entity data", "Scoreboard", "Can't keep up", "Summoned", "spawned", "Bot",
        "ERROR", "Exception", "error", "Done (", "Killed", "player", "Player", "No entity", "That player"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:260])