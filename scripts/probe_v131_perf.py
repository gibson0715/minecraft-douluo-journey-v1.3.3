# -*- coding: utf-8 -*-
"""V1.3.1 轻量专项：Bot 跨维度与 Boss 战场禁飞 + 唐门二次进入是否卡顿"""
import re, subprocess, threading, time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = ROOT / "work_gameplay" / "probe_v131_perf_out.txt"
lines = []
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
f = OUT.open("w", encoding="utf-8")
def reader():
    for l in p.stdout:
        s = l.rstrip("\n"); lines.append(s); f.write(s + "\n"); f.flush()
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.3)
print("done at", round(time.time() - t0, 1), flush=True)
time.sleep(12)
print("idle after 12s, warn count:", sum("Can't keep up" in l for l in lines), flush=True)

def send(cmd, wait=0.35):
    i = len(lines); p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait); return lines[i:]

def tagdump(label):
    print(label, [l for l in lines[-20:] if "Can't keep up" in l], flush=True)

send("player v131bot spawn", 1.2)
time.sleep(1.5)
for sc, val in [("dl_awakened", 1), ("dl_power", 99), ("dl_rings", 9), ("dl_tm_fight", 0), ("dl_wuhun", 1)]:
    send(f"scoreboard players set v131bot {sc} {val}", 0.15)
send("gamemode survival v131bot", 0.3)
send("effect give v131bot minecraft:resistance 9999 4", 0.3)
send("tag v131bot remove dl_nofly", 0.2)

# Boss arena
i = len(lines)
send("execute in douluo:boss_arena as v131bot run tp @s 0.5 40 0.5 0 0", 0.6)
time.sleep(1.0)
send("execute in douluo:boss_arena positioned 0.5 40 0.5 as @a[distance=..5] run say BOT_IN_ARENA", 0.4)
send("data get entity v131bot abilities", 0.4)
send("data get entity v131bot Pos", 0.4)
print("--- arena phase ---")
for l in lines[i:]:
    if "Teleported" in l or "BOT_IN_ARENA" in l or "mayfly" in l or "Pos" in l or "Can't keep" in l:
        print(l, flush=True)
# leave to overworld
i = len(lines)
send("execute in minecraft:overworld as v131bot run tp @s -1799.5 72 540.5 0 0", 0.6)
time.sleep(1.2)
send("execute in minecraft:overworld positioned -1799.5 72 540.5 as @a[distance=..5] run say BOT_IN_OW", 0.4)
send("data get entity v131bot abilities", 0.4)
print("--- overworld return ---")
for l in lines[i:]:
    if "Teleported" in l or "BOT_IN_OW" in l or "mayfly" in l or "Can't keep" in l:
        print(l, flush=True)

# Tangmen entry #1, #2 timing
for n in (1, 2):
    i = len(lines)
    send("execute in douluo:tangmen_realm as v131bot run tp @s 0.5 -16 24.5 180 0", 0.4)
    time.sleep(4.0)
    send("execute in douluo:tangmen_realm positioned 0.5 -16 24.5 as @a[distance=..5] run say BOT_IN_TM", 0.4)
    print(f"--- tangmen entry {n} ---")
    for l in lines[i:]:
        if "Teleported" in l or "BOT_IN_TM" in l or "Can't keep" in l:
            print(l, flush=True)
    send("execute in minecraft:overworld as v131bot run tp @s -1799.5 72 540.5 0 0", 0.6)
    time.sleep(2.0)

send("stop", 1.0)
try:
    p.wait(timeout=20)
except Exception:
    p.kill()
f.close()