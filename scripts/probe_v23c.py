# -*- coding: utf-8 -*-
"""v23 探针 C：/forceload 用方块坐标（之前误当区块坐标导致实体落在未加载区块）。
严格验证 A 带 dl_ 标签岩浆怪不分裂；B 普通岩浆怪仍分裂；C 竞技场 dl_boss 岩浆怪死亡无残留；D 三区域旧残留被 second_tick 清理。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v23c.log"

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

# ---- A. 野外已加载区块：带 dl_ 标签岩浆怪死亡不分裂 ----
send("say @@A_START", 0.1)
send("execute in minecraft:overworld run forceload add 288 288 320 320", 2.0)
send('execute in minecraft:overworld positioned 300 120 300 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\',Tags:["dl_boss","dl_boss_probeA"]}', 0.5)
send("execute in minecraft:overworld positioned 300 120 300 run data get entity @e[tag=dl_boss_probeA,limit=1] Health", 0.15)
send("execute in minecraft:overworld positioned 300 120 300 run damage @e[tag=dl_boss_probeA,limit=1] 10000 minecraft:out_of_world", 0.5)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[type=minecraft:magma_cube,distance=..40] run say @@A_FAIL_SPLIT_CUBES", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 unless entity @e[type=minecraft:magma_cube,distance=..40] run say @@A_OK_NO_SPLIT", 0.1)

# ---- B. 野外：普通无标签岩浆怪仍正常分裂 ----
send("say @@B_START", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 run summon minecraft:magma_cube ~ ~ ~ {Size:4,Tags:[\"probe_normal\"]}", 0.4)
send("execute in minecraft:overworld positioned 300 120 300 run data get entity @e[tag=probe_normal,limit=1] Health", 0.15)
send("execute in minecraft:overworld positioned 300 120 300 run damage @e[tag=probe_normal,limit=1] 10000 minecraft:out_of_world", 0.6)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[type=minecraft:magma_cube,distance=..40] run say @@B_OK_NORMAL_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 unless entity @e[type=minecraft:magma_cube,distance=..40] run say @@B_FAIL_NO_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 run kill @e[type=minecraft:magma_cube,distance=..40]", 0.3)
send("execute in minecraft:overworld run forceload remove 288 288 320 320", 0.3)

# ---- C. 竞技场：dl_boss 岩浆怪 Boss 死亡无残留 ----
send("say @@C_START", 0.1)
send("execute in douluo:boss_arena run forceload add -64 -128 0 0", 1.5)
send("scoreboard players set #arena dl_arena_busy 1", 0.1)
send('execute in douluo:boss_arena positioned -25 28 -54 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\',Tags:["dl_boss","dl_boss_probeC"]}', 0.5)
send("execute in douluo:boss_arena positioned -25 28 -54 run data get entity @e[tag=dl_boss_probeC,limit=1] Health", 0.15)
send("execute in douluo:boss_arena positioned -25 28 -54 run damage @e[tag=dl_boss_probeC,limit=1] 10000 minecraft:out_of_world", 0.05)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@C_FAIL_CUBES_EXIST", 0.1)
send("execute in douluo:boss_arena unless entity @e[type=minecraft:magma_cube] run say @@C_OK_NO_CUBES", 0.2)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)

# ---- D. 旧存档无标签 Boss 名牌岩浆怪残留被 second_tick 清理 ----
send("say @@D_START", 0.1)
send("execute in minecraft:overworld run forceload add 1984 416 2016 448", 1.5)
send("execute in douluo:slaughter_city run forceload add 0 0 16 16", 1.0)
send('execute in douluo:boss_arena positioned -25 28 -54 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.15)
send('execute in minecraft:overworld positioned 1990 90 430 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"天青牛蟒","italic":false}\'}', 0.15)
send('execute in douluo:slaughter_city positioned 5 60 5 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.15)
send("execute in douluo:boss_arena positioned -25 28 -54 run data get entity @e[type=minecraft:magma_cube,limit=1] Health", 0.1)
send("execute in minecraft:overworld positioned 1990 90 430 run data get entity @e[type=minecraft:magma_cube,limit=1] Health", 0.1)
send("execute in douluo:slaughter_city positioned 5 60 5 run data get entity @e[type=minecraft:magma_cube,limit=1] Health", 0.1)
send("say @@D_WAIT", 6.0)
send("scoreboard players get #tick dl_tick", 0.1)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_ARENA_LEFT", 0.1)
send("execute in minecraft:overworld run forceload add 1984 416 2016 448", 0.1)
send("execute in minecraft:overworld positioned 1984 75 430 if entity @e[type=minecraft:magma_cube,tag=!dl_boss,distance=..120] run say @@D_FAIL_OVERWORLD_LEFT", 0.1)
send("execute in douluo:slaughter_city if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_SLAUGHTER_LEFT", 0.1)
send("say @@D_CHECK_DONE", 0.2)

send("execute in minecraft:overworld run forceload remove 1984 416 2016 448", 0.2)
send("execute in douluo:slaughter_city run forceload remove 0 0 16 16", 0.2)
send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
for l in lines:
    if any(k in l for k in ["@@", "ERROR", "Exception", "Can't keep up", "too long", "dl_tick has", "Killed", "Applied", "Summoned", "Health", "No entity", "forceload", "Marked", "Unmarked"]):
        print(l[:300])