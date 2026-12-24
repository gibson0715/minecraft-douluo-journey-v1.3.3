# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines=[]
def rd():
    for l in p.stdout: lines.append(l.rstrip("\n"))
threading.Thread(target=rd,daemon=True).start()
t0=time.time()
while time.time()-t0<150 and not any("Done (" in l for l in lines): time.sleep(0.5)
def send(c,w=0.8):
    print(">>>",c); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
for c in [
 "execute in minecraft:overworld positioned 1966 71 422 run locate biome douluo:xingdou_lake",
 "execute in minecraft:overworld positioned 1966 71 422 run locate biome douluo:xingdou_forest",
 "execute in minecraft:overworld positioned -1252 66 -232 run locate biome douluo:hunt_soul_forest",
 "execute in minecraft:overworld positioned -520 70 -1686 run locate biome douluo:luori_forest",
 "execute in minecraft:overworld positioned 2200 92 -3200 run locate biome douluo:jibei",
]:
    send(c,2.0)
    for l in lines[-8:]:
        if "nearest" in l or "could not" in l.lower() or "biome" in l.lower(): print("   ",l[:260])
send("stop",1.5)
try: p.wait(timeout=20)
except Exception: p.kill()
