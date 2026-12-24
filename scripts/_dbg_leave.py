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
print("started", round(time.time() - t0, 1))
time.sleep(2)

def send(c, w=0.8, show=True):
    i = len(lines)
    p.stdin.write(c + "\n"); p.stdin.flush()
    time.sleep(w)
    out = lines[i:]
    if show:
        print(">>>", c)
        for l in out:
            print("   |", l[:260])
    return out

send("player v37bot spawn", 2.0)
time.sleep(2.0)
send("gamemode creative v37bot", 0.4)
send("scoreboard objectives add dl_trigger dummy", 0.3) if False else None
send("execute in douluo:tangmen_realm run tp v37bot 38.5 -16.0 56.5", 1.0)
send("data get entity v37bot Pos", 0.5)
send("data get entity v37bot Dimension", 0.5)
send("scoreboard players set v37bot dl_trigger 143", 0.4, show=False)
send("scoreboard players enable v37bot dl_trigger", 0.3, show=False)
# 直接用 trigger 指令测试
send("execute as v37bot run trigger dl_trigger set 143", 1.5)
send("data get entity v37bot Pos", 0.5)
send("data get entity v37bot Dimension", 0.5)
# 直接调用函数
send("execute as v37bot run function douluo:gameplay/tangmen/leave_realm", 1.0)
send("data get entity v37bot Pos", 0.5)
send("data get entity v37bot Dimension", 0.5)
# 直接 tp 到目标点看落点
send("execute in minecraft:overworld run tp v37bot 1346.5 72.0 -1677.5 0 0", 1.0)
send("data get entity v37bot Pos", 0.5)
send("data get entity v37bot Dimension", 0.5)
send("execute in minecraft:overworld positioned 1346.5 72 -1677.5 if entity @a[name=v37bot,distance=..4] run say LEAVE_OK", 0.6)
send("player v37bot kill", 0.5, show=False)
p.stdin.write("stop\n"); p.stdin.flush()
try:
    p.wait(timeout=15)
except Exception:
    p.kill()