# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def r():
    for l in p.stdout: lines.append(l.rstrip("\n"))
threading.Thread(target=r,daemon=True).start()
t0=time.time()
while time.time()-t0<180 and not any("Done (" in l for l in lines): time.sleep(0.3)
time.sleep(10)
def send(cmd, wait=0.3):
    p.stdin.write(cmd+"\n"); p.stdin.flush(); time.sleep(wait)
def mark(label, secs=5):
    i=len(lines); print(f"--- {label} ---", flush=True); time.sleep(secs)
    for l in lines[i:]:
        if "Teleported" in l or "Can't keep" in l: print(l, flush=True)
send("player v131bot spawn",1.0); time.sleep(1.0)
for c in ["scoreboard players set v131bot dl_awakened 1","scoreboard players set v131bot dl_power 99","scoreboard players set v131bot dl_rings 9","scoreboard players set v131bot dl_wuhun 1","gamemode survival v131bot","effect give v131bot minecraft:resistance 9999 4"]:
    send(c,0.15)
time.sleep(1.5)
i=len(lines); send("execute in minecraft:overworld as v131bot run tp @s -1799.5 72 540.5 0 0",0.3); print("--- overworld far hop ---",flush=True); time.sleep(4)
for l in lines[i:]:
    if "Teleported" in l or "Can't keep" in l: print(l,flush=True)
i=len(lines); send("execute in minecraft:overworld as v131bot run tp @s 0.5 101 0.5 0 0",0.3); print("--- overworld back to spawn ---",flush=True); time.sleep(4)
for l in lines[i:]:
    if "Teleported" in l or "Can't keep" in l: print(l,flush=True)
i=len(lines); send("execute in douluo:tangmen_realm as v131bot run tp @s 0.5 -16 24.5 180 0",0.3); print("--- tangmen entry 1 ---",flush=True); time.sleep(5)
for l in lines[i:]:
    if "Teleported" in l or "Can't keep" in l: print(l,flush=True)
i=len(lines); send("execute in minecraft:overworld as v131bot run tp @s -1799.5 72 540.5 0 0",0.3); time.sleep(25)
i=len(lines); send("execute in douluo:tangmen_realm as v131bot run tp @s 0.5 -16 24.5 180 0",0.3); print("--- tangmen entry 2 after 25s ---",flush=True); time.sleep(5)
for l in lines[i:]:
    if "Teleported" in l or "Can't keep" in l: print(l,flush=True)
send("stop",0.5)
try: p.wait(timeout=20)
except Exception: p.kill()