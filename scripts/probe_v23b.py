# -*- coding: utf-8 -*-
"""v23 探针 B：避开启动卡顿与旧清理逻辑干扰，严格验证：
A 带 dl_ 标签的岩浆怪（野外远离清理区）死亡不分裂；
B 普通无标签岩浆怪（野外）仍正常分裂（证明没误伤原版）；
C 竞技场里带 dl_boss 的岩浆怪 Boss 死亡后 0.3s 内无任何残留；
D 三类区域里旧存档的无标签 Boss 名牌岩浆怪残留被 second_tick 清理；
E #tick 计时器正常推进。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v23b.log"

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


time.sleep(8.0)  # 等启动期区块加载卡顿过去
send("gamerule doMobSpawning false", 0.3)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)
send("scoreboard players set #arena dl_arena_stage 0", 0.1)
send("scoreboard players get #tick dl_tick", 0.1)
time.sleep(1.5)
send("scoreboard players get #tick dl_tick", 0.1)

# ---- A. 野外：带 dl_ 标签的岩浆怪死亡不分裂 ----
send("say @@A_START", 0.1)
send("execute in minecraft:overworld run forceload add 18 18 19 19", 2.0)  # 区块 18..19 → 方块 288..319
send('execute in minecraft:overworld positioned 300 120 300 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\',Tags:["dl_boss","dl_boss_probeA"]}', 0.5)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[tag=dl_boss_probeA,distance=..20] run say @@A_SUMMONED", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 run damage @e[tag=dl_boss_probeA,limit=1] 10000 minecraft:out_of_world", 0.5)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[tag=dl_boss_probeA,distance=..20] run say @@A_FAIL_STILL_ALIVE", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[type=minecraft:magma_cube,distance=..30] run say @@A_FAIL_SPLIT_CUBES", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 unless entity @e[type=minecraft:magma_cube,distance=..30] run say @@A_OK_NO_SPLIT", 0.1)

# ---- B. 野外：普通岩浆怪（无 dl_ 标签）仍正常分裂 ----
send("say @@B_START", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 run summon minecraft:magma_cube ~ ~ ~ {Size:4,Tags:[\"probe_normal\"]}", 0.5)
send("execute in minecraft:overworld positioned 300 120 300 run damage @e[tag=probe_normal,limit=1] 10000 minecraft:out_of_world", 0.6)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[type=minecraft:magma_cube,distance=..30] run say @@B_OK_NORMAL_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 unless entity @e[type=minecraft:magma_cube,distance=..30] run say @@B_FAIL_NO_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 run kill @e[type=minecraft:magma_cube,distance=..30]", 0.3)
send("execute in minecraft:overworld run forceload remove 18 18 19 19", 0.3)

# ---- C. 竞技场：dl_boss 岩浆怪 Boss（busy=1 防旧逻辑误杀）死亡无残留 ----
send("say @@C_START", 0.1)
send("scoreboard players set #arena dl_arena_busy 1", 0.1)
send("execute in douluo:boss_arena run forceload add -2 -4 0 0", 1.0)
send('execute in douluo:boss_arena positioned 0 26 0 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\',Tags:["dl_boss","dl_boss_probeC"]}', 0.5)
send("execute in douluo:boss_arena if entity @e[tag=dl_boss_probeC] run say @@C_SUMMONED", 0.1)
send("execute in douluo:boss_arena run damage @e[tag=dl_boss_probeC,limit=1] 10000 minecraft:out_of_world", 0.05)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@C_FAIL_CUBES_EXIST", 0.1)
send("execute in douluo:boss_arena unless entity @e[type=minecraft:magma_cube] run say @@C_OK_NO_CUBES", 0.2)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)

# ---- D. 旧存档无标签「泰坦巨猿/天青牛蟒」残留被 second_tick 清理 ----
send("say @@D_START", 0.1)
send("execute in minecraft:overworld run forceload add 124 26 125 27", 1.5)  # 区块 124..125 → 方块 1984..2015，26..27 → 416..447
send('execute in douluo:boss_arena positioned 3 26 3 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.1)
send('execute in minecraft:overworld positioned 1990 90 430 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"天青牛蟒","italic":false}\'}', 0.1)
send("execute in douluo:slaughter_city run forceload add 0 0 1 1", 1.0)
send('execute in douluo:slaughter_city positioned 5 60 5 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.1)
send("say @@D_WAIT", 6.0)
send("scoreboard players get #tick dl_tick", 0.1)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_ARENA_LEFT", 0.1)
send("execute in minecraft:overworld positioned 1984 75 430 if entity @e[type=minecraft:magma_cube,tag=!dl_boss,distance=..120] run say @@D_FAIL_OVERWORLD_LEFT", 0.1)
send("execute in douluo:slaughter_city if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_SLAUGHTER_LEFT", 0.1)
send("say @@D_CHECK_DONE", 0.2)

send("execute in minecraft:overworld run forceload remove 124 26 125 27", 0.2)
send("execute in douluo:slaughter_city run forceload remove 0 0 1 1", 0.2)
send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
for l in lines:
    if any(k in l for k in ["@@", "ERROR", "Exception", "Can't keep up", "too long", "dl_tick has", "Killed", "Applied", "Summoned"]):
        print(l[:300])