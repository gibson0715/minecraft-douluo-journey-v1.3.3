# -*- coding: utf-8 -*-
"""v26c：查清 boss_arena 里“多出来的 summoned 魂兽”从哪来：清场后高频 0.6s 采样 魂兽数量+名字+位置+标签。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v26c.log"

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


def send(cmd, wait=0.12):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("say @@C_START", 0.3)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 0.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.5)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.3)


def snap(tag):
    send(f"say @@SNAP {tag}", 0.05)
    send("execute in douluo:boss_arena if entity @e[tag=dl_soulbeast] run say HAS_BEAST", 0.1)
    send("execute in douluo:boss_arena as @e[tag=dl_soulbeast] at @s run data get entity @s CustomName", 0.08)
    send("execute in douluo:boss_arena as @e[tag=dl_soulbeast] at @s run data get entity @s Pos", 0.08)
    send("execute in douluo:boss_arena if entity @e[tag=dl_boss] run say HAS_BOSS", 0.08)


snap("AFTER_CLEAN")
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn dark_gold_bear", 0.3)
for i in range(12):
    snap(f"T{i}")
    time.sleep(0.6)
send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)