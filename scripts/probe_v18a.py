# -*- coding: utf-8 -*-
"""v18A 探针：核实专用服上 execute in douluo:boss_arena 对 @e 选择器/ summon / kill 的真实行为。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v18a.log"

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
while time.time() - start < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.4):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("gamerule doMobSpawning false", 0.2)
send("execute in douluo:boss_arena positioned 3 30 3 run summon minecraft:armor_stand ~ ~ ~ {Tags:[\"dl_t_a\"]}", 0.5)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_t_a,limit=1] Pos", 0.5)
send("execute in douluo:boss_arena run kill @e[type=minecraft:armor_stand,tag=dl_t_a]", 0.5)
send("execute in minecraft:overworld run data get entity @e[tag=dl_t_a,limit=1] Pos", 0.5)
send("execute in douluo:boss_arena positioned 3 30 3 run summon minecraft:armor_stand ~ ~ ~ {Tags:[\"dl_t_b\"]}", 0.5)
send("execute in minecraft:overworld run data get entity @e[tag=dl_t_b,limit=1] Pos", 0.5)
send("execute in douluo:boss_arena positioned 3 30 3 run summon minecraft:armor_stand ~ ~ ~ {Tags:[\"dl_t_c\"]}", 0.5)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_t_c,limit=1] Pos", 0.5)
send("execute in douluo:boss_arena run tp @e[tag=dl_t_c,limit=1] 7 30 7", 0.5)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["dl_t_", "No entity", "Killed", "Summoned", "armor_stand", "Teleported", "ERROR", "Exception"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:400])