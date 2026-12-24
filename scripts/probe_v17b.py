# -*- coding: utf-8 -*-
"""v17B 探针（不手动调用去重函数）：
1) 启动后等待 5 秒，forceload query 应为空（说明 load→schedule 40t 的 dedupe_v17_apply 自动执行并取消了 forceload）；
2) 停服后扫描存档：overworld 的 23 份 deep_sea_whale 应自动去重为 1 份、bi_dong 1 份；
3) 泰坦巨猿 4 格内假人：震地践踏命中判定应使假人掉血。
"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v17b.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-Ddouluo.boss.debug=true", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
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
while time.time() - start < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.5):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


time.sleep(5.0)
send("forceload query", 0.8)
send("scoreboard objectives add dl_dbg dummy", 0.2)
send("gamerule doMobSpawning false", 0.2)
send("difficulty normal", 0.3)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 10.5 run summon minecraft:husk ~ ~ ~ {Tags:[\"dl_target_dummy\"],NoAI:1b,Silent:1b,PersistenceRequired:1b,Attributes:[{Name:\"minecraft:generic.max_health\",Base:100000.0d},{Name:\"minecraft:generic.knockback_resistance\",Base:1.0d}],Health:100000.0f}", 0.4)
send("scoreboard players set #arena dl_arena_boss 1", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 1.0)
for i in range(7):
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_target_dummy,limit=1] Health", 0.25)
    send("execute in douluo:boss_arena store result score #fx dl_dbg if entity @e[tag=dl_boss_fx]", 0.25)
    send("scoreboard players get #fx dl_dbg", 0.25)
    time.sleep(0.5)
send("function douluo:gameplay/boss/arena_reset", 0.5)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["Husk has the following", "#fx has", "force load", "ERROR", "Exception", "Failed", "[dl-boss]", "Executed 308", "307 command", "306 command"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:600])