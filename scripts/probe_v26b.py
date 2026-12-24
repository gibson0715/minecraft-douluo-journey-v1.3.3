# -*- coding: utf-8 -*-
"""v26b 聚焦探针：查 T3（敌对载体 RAVAGER 为什么 7 秒不攻击）+ 清点魂兽数量/类型 + 中立 ZOGLIN 行为对照。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v26b.log"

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
while time.time() - start < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
time.sleep(5.0)


def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("say @@B_START", 0.3)
send("gamerule doMobLoot true", 0.15)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 2.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.3)
send("execute in douluo:boss_arena run effect give Bot minecraft:resistance 120 4 true", 0.2)

# --- A: 敌对 RAVAGER 暗金恐爪熊 ---
send("say @@A_SPAWN", 0.1)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn dark_gold_bear", 0.6)
for i in range(6):
    send(f"say @@A{i}", 0.05)
    send("execute in douluo:boss_arena store result score #c dl_probe run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] Health 100", 0.1)
    send("execute in douluo:boss_arena run data get entity Bot Health", 0.15)
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] Pos", 0.15)
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] id", 0.15)
    time.sleep(1.3)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] Tags", 0.3)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] Brain", 0.3)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] AttackTime", 0.2)
# 数量清点
send("say @@A_CNT", 0.05)
send("scoreboard players set #c dl_probe -1", 0.08)
send("execute in douluo:boss_arena store result score #c dl_probe if entity @e[tag=dl_soulbeast]", 0.15)
send("scoreboard players get #c dl_probe", 0.15)
# 逐个列出
send("execute in douluo:boss_arena as @e[tag=dl_soulbeast] run data get entity @s id", 0.2)
send("execute in douluo:boss_arena run kill @e[tag=dl_soulbeast]", 0.4)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.3)
send("execute in douluo:boss_arena run kill @e[type=minecraft:experience_orb]", 0.3)
send("execute in douluo:boss_arena run effect give Bot minecraft:instant_health 1 20", 0.3)

# --- B: 中立 ZOGLIN 曼陀罗蛇（对照：不应伤害 Bot）---
send("say @@B_SPAWN", 0.1)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn mandala_snake", 0.6)
for i in range(4):
    send(f"say @@B{i}", 0.05)
    send("execute in douluo:boss_arena run data get entity Bot Health", 0.15)
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] Pos", 0.15)
    time.sleep(1.5)
send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)