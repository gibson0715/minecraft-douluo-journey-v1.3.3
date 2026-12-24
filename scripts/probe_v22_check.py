# -*- coding: utf-8 -*-
"""v22 综合探针：G 键 toggle（开→关）、作弊指令页函数、魂兽图鉴/生成、玩家击退魂兽（LivingEntityMixin）。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v22.log"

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

# 1) G 键 toggle 开→关
send("say @@T1_ON", 0.1)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.6)
send("execute as Bot if entity @s[tag=dl_wuhun_on] run say RESULT_ON1_TAG_YES", 0.15)
send("execute as Bot if entity @s[tag=dl_wuhun_on] unless score @s dl_wuhun_active matches 1 run say RESULT_ON1_SCORE_MISMATCH", 0.15)
send("say @@T2_OFF", 0.1)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.7)
send("execute as Bot unless entity @s[tag=dl_wuhun_on] run say RESULT_OFF2_TAG_GONE", 0.15)
send("execute as Bot if score @s dl_wuhun_active matches 0 run say RESULT_OFF2_SCORE_ZERO", 0.15)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.7)
send("execute as Bot if entity @s[tag=dl_wuhun_on] run say RESULT_ON3_TAG_YES", 0.15)
send("execute as Bot at @s run trigger dl_trigger set 31", 0.7)
send("execute as Bot unless entity @s[tag=dl_wuhun_on] run say RESULT_OFF4_TAG_GONE", 0.15)

# 2) 作弊函数执行无报错
send("say @@CHEATS", 0.1)
send("execute as Bot run function douluo:gameplay/help", 0.5)
send("execute as Bot run function douluo:gameplay/help_cheats", 0.5)
for pg in ["basic", "skills", "items", "boss1", "boss2", "shalu", "tp", "level", "npc"]:
    send(f"execute as Bot run function douluo:gameplay/help_cheats/{pg}", 0.45)
send("execute as Bot run function douluo:shalu/help", 0.5)

# 3) 魂兽图鉴 + 生成 + 击退
send("say @@BEASTS", 0.1)
send("douluo_beast list", 0.5)
send("execute in douluo:boss_arena positioned -22 26 -54 run douluo_beast spawn mandala_snake", 0.8)
send("say @@KB", 0.1)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Motion", 0.2)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.2)
send("execute in douluo:boss_arena run damage @e[tag=dl_soulbeast,limit=1] 1 minecraft:player_attack by Bot", 0.15)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Motion", 0.15)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.5)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Motion", 0.2)
# Boss 载体击退
send("execute in douluo:boss_arena run function douluo:gameplay/boss/do_bi_dong", 0.6)
send("say @@BOSS_KB", 0.1)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] Motion", 0.2)
send("execute in douluo:boss_arena run damage @e[tag=dl_boss_bi_dong,limit=1] 1 minecraft:player_attack by Bot", 0.15)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] Motion", 0.2)

send("player Bot kill", 0.3)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_bi_dong]", 0.2)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_bi_dong]", 0.2)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_bi_dong]", 0.2)
send("execute in douluo:boss_arena run douluo_beast clear", 0.2)
send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
for l in lines:
    if any(k in l for k in ["@@", "RESULT_", "entity data", "ERROR", "Exception", "Unknown", "Failed", "Couldn", "魂兽图鉴", "★", "已生成魂兽", "已清除"]):
        print(l[:400])