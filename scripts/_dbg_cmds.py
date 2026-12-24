# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="gbk", errors="replace", bufsize=1)

def reader():
    for line in p.stdout:
        lines.append(line.rstrip("\n"))

threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", time.time() - t0)
time.sleep(2)

def send(c, w=0.6):
    i = len(lines)
    p.stdin.write(c + "\n"); p.stdin.flush()
    time.sleep(w)
    return lines[i:]

cmds = [
    "say PING",
    "execute in douluo:tangmen_realm if block -56 -17 -56 minecraft:polished_blackstone_bricks run say TEST_Q5",
    "execute in douluo:tangmen_realm if block 56 -17 56 minecraft:sea_lantern run say TEST_Q7",
    "execute in douluo:tangmen_realm if block 32 -14 40 minecraft:stone_bricks run say TEST_Q8",
    "execute in douluo:tangmen_realm if block 55 -17 56 minecraft:water run say TEST_Q9",
    "execute in douluo:tangmen_realm if block 56 -17 57 minecraft:sea_lantern run say TEST_Q10",
    "execute in douluo:tangmen_realm run data get block -56 -17 -56",
    "execute in douluo:tangmen_realm run data get block 56 -17 56",
    "execute in douluo:tangmen_realm run data get block 32 -14 40",
    "execute in douluo:tangmen_realm run data get block 55 -17 56",
    "execute in douluo:tangmen_realm run data get block 56 -17 57",
    "execute in douluo:tangmen_realm run data get block -38 -13 -56",
]
for c in cmds:
    out = send(c, 0.8)
    print(">>>", c)
    for l in out:
        print("   |", l[:300])
p.stdin.write("stop\n"); p.stdin.flush()
try:
    p.wait(timeout=15)
except Exception:
    p.kill()