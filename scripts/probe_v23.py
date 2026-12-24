# -*- coding: utf-8 -*-
"""v23 探针：验证 Boss 载体（带 dl_ 标签的岩浆怪）死亡不再分裂；无标签残留被 second_tick 清理；普通岩浆怪仍正常分裂。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v23.log"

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


send("gamerule doMobSpawning false", 0.3)
send("gamerule doFireTick false", 0.1)
send("scoreboard players set #arena dl_arena_busy 0", 0.1)
send("scoreboard players set #arena dl_arena_stage 0", 0.1)
send("execute in douluo:boss_arena run forceload add -32 -64 0 0", 0.8)

# ---- A. 带 dl_ 标签的 Boss 岩浆怪死亡：不得分裂 ----
send("say @@A_SUMMON_BOSS", 0.1)
send('execute in douluo:boss_arena positioned 0 26 0 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\',Tags:["dl_boss","dl_boss_probe"]}', 0.3)
send("execute in douluo:boss_arena if entity @e[tag=dl_boss_probe] run say @@A_BOSS_ALIVE", 0.1)
send("execute in douluo:boss_arena run damage @e[tag=dl_boss_probe,limit=1] 10000 minecraft:out_of_world", 0.05)
send("say @@A_AFTER_KILL", 0.05)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@A_FAIL_CUBES_EXIST", 0.1)
send("execute in douluo:boss_arena unless entity @e[type=minecraft:magma_cube] run say @@A_OK_NO_CUBES", 0.3)

# ---- B. 旧存档残留（无标签、带 Boss 名牌的 Size 19 岩浆怪）由 second_tick 兜底清理 ----
send("say @@B_LEGACY_ARENA", 0.1)
send('execute in douluo:boss_arena positioned 3 26 3 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"泰坦巨猿","italic":false}\'}', 0.1)
send("execute in minecraft:overworld positioned 1984 90 430 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:'{\"text\":\"天青牛蟒\",\"italic\":false}'}", 0.1)
send("execute in douluo:slaughter_city positioned 0 60 0 run summon minecraft:magma_cube ~ ~ ~ {Size:19,NoAI:1b,PersistenceRequired:1b,CustomName:'{\"text\":\"泰坦巨猿\",\"italic\":false}'}", 0.1)
send("say @@B_WAIT_3S", 3.2)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@B_FAIL_ARENA_LEFT", 0.1)
send("execute in minecraft:overworld positioned 1984 75 430 if entity @e[type=minecraft:magma_cube,tag=!dl_boss,distance=..120] run say @@B_FAIL_OVERWORLD_LEFT", 0.1)
send("execute in douluo:slaughter_city if entity @e[type=minecraft:magma_cube] run say @@B_FAIL_SLAUGHTER_LEFT", 0.1)
send("say @@B_CHECK_DONE", 0.2)

# ---- C. 普通野生岩浆怪（无 dl_ 标签、非执行区域）仍按原版分裂 ----
send("say @@C_SUMMON_NORMAL", 0.1)
send("forceload add 0 0 32 32", 0.6)
send("execute in minecraft:overworld positioned 300 120 300 run summon minecraft:magma_cube ~ ~ ~ {Size:4,Tags:[\"probe_normal\"]}", 0.2)
send("execute in minecraft:overworld positioned 300 120 300 run damage @e[tag=probe_normal,limit=1] 10000 minecraft:out_of_world", 0.4)
send("execute in minecraft:overworld positioned 300 120 300 if entity @e[type=minecraft:magma_cube,distance=..30] run say @@C_OK_NORMAL_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 unless entity @e[type=minecraft:magma_cube,distance=..30] run say @@C_FAIL_NO_SPLIT", 0.1)
send("execute in minecraft:overworld positioned 300 120 300 run kill @e[type=minecraft:magma_cube,distance=..30]", 0.2)
send("forceload remove 0 0 32 32", 0.2)

# ---- D. 用 /kill 再测一次 dl_boss（另一条死亡路径） ----
send("say @@D_KILL_CMD", 0.1)
send('execute in douluo:boss_arena positioned 0 26 0 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,CustomName:\'{"text":"天青牛蟒","italic":false}\',Tags:["dl_boss","dl_boss_probe2"]}', 0.3)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_probe2]", 0.05)
send("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube] run say @@D_FAIL_CUBES_EXIST", 0.1)
send("execute in douluo:boss_arena unless entity @e[type=minecraft:magma_cube] run say @@D_OK_NO_CUBES", 0.2)

send("execute in douluo:boss_arena positioned 0 26 0 run summon minecraft:magma_cube ~ ~ ~ {Size:40,NoAI:1b,PersistenceRequired:1b,Tags:[\"dl_boss\",\"dl_boss_probe3\"]}", 0.2)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_probe3]", 0.2)

send("execute in douluo:boss_arena run forceload remove all", 0.2)
send("stop", 0.8)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)
print("\n===== timeline =====", flush=True)
for l in lines:
    if any(k in l for k in ["@@", "ERROR", "Exception", "Mixin", "SlimeEntity", "Failed", "No entity"]):
        print(l[:300])