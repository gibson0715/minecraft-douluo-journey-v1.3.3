# -*- coding: utf-8 -*-
"""v17D 诊断：execute in douluo:boss_arena 的 summon/查询到底落在哪个维度（停服后扫存档确认）。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v17d.log"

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
print("started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.5):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


time.sleep(3.0)
send("execute in douluo:boss_arena positioned 0.5 26 14.5 run summon minecraft:marker ~ ~ ~ {Tags:[\"probe_ar\"]}", 0.5)
send("execute in douluo:boss_arena run summon minecraft:armor_stand 1 27 15 {Tags:[\"probe_ar2\"]}", 0.5)
send("execute in minecraft:overworld run summon minecraft:marker 0 200 0 {Tags:[\"probe_ow\"]}", 0.5)
print("--- query from plain console ---")
send("data get entity @e[tag=probe_ar,limit=1] Pos", 0.4)
send("data get entity @e[tag=probe_ar2,limit=1] Pos", 0.4)
send("data get entity @e[tag=probe_ow,limit=1] Pos", 0.4)
print("--- query from execute in boss_arena ---")
send("execute in douluo:boss_arena run data get entity @e[tag=probe_ar,limit=1] Pos", 0.4)
send("execute in douluo:boss_arena run data get entity @e[tag=probe_ar2,limit=1] Pos", 0.4)
send("execute in douluo:boss_arena run data get entity @e[tag=probe_ow,limit=1] Pos", 0.4)
print("--- query from execute in overworld ---")
send("execute in minecraft:overworld run data get entity @e[tag=probe_ar,limit=1] Pos", 0.4)
send("execute in minecraft:overworld run data get entity @e[tag=probe_ar2,limit=1] Pos", 0.4)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ("has the following", "No entity", "Summoned", "force load", "ERROR", "Exception", "Unknown")):
        print(l[:400])