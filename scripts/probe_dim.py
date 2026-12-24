# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.3)
time.sleep(6)

def send(cmd, wait=0.35):
    i = len(lines); p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait); return [l for l in lines[i:] if "Can't keep" not in l]

def phase(label, cmd):
    i = len(lines)
    send("say ===== " + label + " =====", 0.05)
    send(cmd, 0.6)
    time.sleep(0.8)
    send("execute in douluo:boss_arena positioned 0.5 40 0.5 as @a[distance=..5] run say BOT_IN_ARENA", 0.35)
    send("data get entity v131bot abilities", 0.35)
    send("data get entity v131bot Dimension", 0.35)
    print("---", label, "---", flush=True)
    for l in lines[i:]:
        if any(k in l for k in ("BOT_IN_ARENA", "mayfly", "Dimension", "Teleported", "=====")):
            print(l, flush=True)

send("player v131bot spawn", 1.0)
time.sleep(1.0)
send("scoreboard players set v131bot dl_awakened 1", 0.15)
send("scoreboard players set v131bot dl_power 99", 0.15)
send("scoreboard players set v131bot dl_rings 9", 0.15)
send("scoreboard players set v131bot dl_wuhun 1", 0.15)
send("gamemode survival v131bot", 0.25)
send("effect give v131bot minecraft:resistance 9999 4", 0.25)

phase("A in-then-as", "execute in douluo:boss_arena as v131bot run tp @s 0.5 40 0.5 0 0")
phase("B as-at-in", "execute as v131bot at @s in douluo:boss_arena run tp @s 0.5 40 0.5 0 0")
phase("C in-run-tp-target", "execute in douluo:boss_arena run tp v131bot 0.5 40 0.5 0 0")
phase("D in-at-as", "execute in douluo:boss_arena at @s as v131bot run tp @s 0.5 40 0.5 0 0")
send("stop", 0.8)
try: p.wait(timeout=20)
except Exception: p.kill()