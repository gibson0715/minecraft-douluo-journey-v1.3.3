# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout:
        lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(8)
def s(c, w=.6):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
s("player dbgq spawn", 2.2); time.sleep(1)
s("gamemode survival dbgq", .3)
s("tag dbgq add dl_in_arena", .3)
s("execute in douluo:boss_arena run tp dbgq 0.5 26 8.5 0 0", .8)
time.sleep(2)
s("execute in minecraft:overworld if entity @a[tag=dl_in_arena] run say @@FOUND_WORLD", .4)
s("execute in douluo:boss_arena if entity @a[tag=dl_in_arena] run say @@FOUND_ARENA", .4)
s("tag dbgq list", .3)
s("data get entity dbgq Pos", .3)
s("stop", .4)
try: p.wait(timeout=12)
except Exception: p.kill()
for l in lines:
    if any(k in l for k in ["FOUND", "dbgq", "DBGQ", "has the following entity data", "Teleported", "tag"]):
        print(l, flush=True)