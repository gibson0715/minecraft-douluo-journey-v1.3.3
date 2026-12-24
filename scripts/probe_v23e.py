# -*- coding: utf-8 -*-
"""v23 探针 E：
1) 岩浆怪 Boss 不分裂 / 普通岩浆怪仍分裂 / 竞技场 dl_boss 死亡无残留 / 三区域旧残留清理（全部 y=200 空中，避免地形干扰）；
2) 魂兽生态实测：Carpet 假人站在星斗中心湖边，观察 SoulBeastManager 是否真的生成载体 + 模型挂载。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v23e.log"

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
send("gamerule doMobLoot false", 0.1)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)
send("scoreboard players set #arena dl_arena_stage 0", 0.1)
send("scoreboard objectives add dl_probe dummy", 0.2)

# ================= Part 1: mixin =================
send("execute in minecraft:overworld run forceload add 288 288 320 320", 1.5)
send("execute in douluo:boss_arena run forceload add -64 -128 0 0", 1.2)

send("say @@A_START", 0.1)
send('execute in minecraft:overworld positioned 300 200 300 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"测试Boss","italic":false}\',Tags:["dl_probe"]}', 0.4)
send("execute in minecraft:overworld positioned 300 200 300 run data get entity @e[tag=dl_probe,limit=1] Tags", 0.15)
send("execute in minecraft:overworld positioned 300 200 300 run damage @e[tag=dl_probe,limit=1] 10000 minecraft:out_of_world", 0.15)
send("execute in minecraft:overworld positioned 300 200 300 if entity @e[type=minecraft:magma_cube,distance=..100] run say @@A_FAIL_SPLIT_CUBES", 0.4)
send("execute in minecraft:overworld positioned 300 200 300 unless entity @e[type=minecraft:magma_cube,distance=..100] run say @@A_OK_NO_SPLIT", 0.1)

send("say @@B_START", 0.1)
send("execute in minecraft:overworld positioned 300 200 300 run summon minecraft:magma_cube ~ ~ ~ {Size:4,Tags:[\"probe_normal\"]}", 0.4)
send("execute in minecraft:overworld positioned 300 200 300 run data get entity @e[tag=probe_normal,limit=1] Tags", 0.15)
send("execute in minecraft:overworld positioned 300 200 300 run damage @e[tag=probe_normal,limit=1] 10000 minecraft:out_of_world", 0.8)
send("execute in minecraft:overworld positioned 300 200 300 if entity @e[type=minecraft:magma_cube,distance=..100] run say @@B_OK_NORMAL_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 200 300 unless entity @e[type=minecraft:magma_cube,distance=..100] run say @@B_FAIL_NO_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 200 300 run kill @e[type=minecraft:magma_cube,distance=..100]", 0.4)

send("say @@C_START", 0.1)
send("scoreboard players set #arena dl_arena_busy 1", 0.1)
send('execute in douluo:boss_arena positioned -25 200 -54 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\',Tags:["dl_boss","dl_boss_probeC"]}', 0.4)
send("execute in douluo:boss_arena positioned -25 200 -54 run data get entity @e[tag=dl_boss_probeC,limit=1] Health", 0.15)
send("execute in douluo:boss_arena positioned -25 200 -54 run damage @e[tag=dl_boss_probeC,limit=1] 10000 minecraft:out_of_world", 0.1)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@C_FAIL_CUBES_EXIST", 0.15)
send("execute in douluo:boss_arena unless entity @e[type=minecraft:magma_cube] run say @@C_OK_NO_CUBES", 0.2)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)

send("say @@D_START", 0.1)
send("execute in minecraft:overworld run forceload add 1968 416 2016 448", 0.8)
send("execute in douluo:slaughter_city run forceload add 0 0 16 16", 0.8)
send('execute in douluo:boss_arena positioned -25 200 -54 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.15)
send('execute in minecraft:overworld positioned 1990 200 430 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"天青牛蟒","italic":false}\'}', 0.15)
send('execute in douluo:slaughter_city positioned 5 200 5 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.15)
send("execute in douluo:boss_arena positioned -25 200 -54 run data get entity @e[type=minecraft:magma_cube,limit=1] Health", 0.1)
send("execute in minecraft:overworld positioned 1990 200 430 run data get entity @e[type=minecraft:magma_cube,limit=1] Health", 0.1)
send("execute in douluo:slaughter_city positioned 5 200 5 run data get entity @e[type=minecraft:magma_cube,limit=1] Health", 0.1)
send("say @@D_WAIT", 6.0)
send("scoreboard players get #tick dl_tick", 0.1)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_ARENA_LEFT", 0.1)
send("execute in minecraft:overworld positioned 1984 75 430 if entity @e[type=minecraft:magma_cube,tag=!dl_boss,distance=..120] run say @@D_FAIL_OVERWORLD_LEFT", 0.1)
send("execute in douluo:slaughter_city if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_SLAUGHTER_LEFT", 0.1)
send("say @@D_CHECK_DONE", 0.2)

# ================= Part 2: soulbeast =================
send("say @@E_START", 0.1)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)
send("execute in minecraft:overworld positioned 1984 76 430 run player Bot spawn", 2.0)
send("execute in minecraft:overworld if entity Bot run say @@E_BOT_OK", 0.1)
send("execute in minecraft:overworld if biome 1984 70 430 douluo:xingdou_lake run say @@E_BIOME_LAKE", 0.1)
send("execute in minecraft:overworld if biome 1984 70 430 douluo:xingdou_forest run say @@E_BIOME_FOREST", 0.1)
send("execute in minecraft:overworld if biome 1984 70 430 minecraft:plains run say @@E_BIOME_PLAINS", 0.1)
send("execute if entity @s", 0.05)
send("say @@E_WAIT_10S", 10.0)
send("execute in minecraft:overworld store result score #beasts dl_probe if entity @e[tag=dl_soulbeast]", 0.15)
send("scoreboard players get #beasts dl_probe", 0.15)
send("execute in minecraft:overworld store result score #models dl_probe if entity @e[tag=dl_soulbeast_model]", 0.15)
send("scoreboard players get #models dl_probe", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Invisible", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] CustomName", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].id", 0.15)
send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].Tags", 0.15)
send("execute in minecraft:overworld run data get entity Bot Pos", 0.15)
send("execute in minecraft:overworld run data get entity Bot Health", 0.15)
send("say @@E_DONE", 0.2)

send("player Bot kill", 0.3)
send("execute in minecraft:overworld run forceload remove 288 288 320 320", 0.2)
send("execute in minecraft:overworld run forceload remove 1968 416 2016 448", 0.2)
send("execute in douluo:slaughter_city run forceload remove 0 0 16 16", 0.2)
send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
on = False
for l in lines:
    if "@@A_START" in l:
        on = True
    if on:
        print(l[:320])