# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="gbk",errors="replace",bufsize=1)
threading.Thread(target=lambda:[lines.append(l.rstrip()) for l in p.stdout],daemon=True).start()
t0=time.time()
while time.time()-t0<120 and not any("Done (" in l for l in lines): time.sleep(0.5)
print('started', any('Done (' in l for l in lines), len(lines), flush=True)
if not any('Done (' in l for l in lines): print(chr(10).join(lines[-15:]), flush=True)
time.sleep(1)
def send(c,w=0.4):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
for c in ["execute in douluo:tangmen_realm run data get entity @e[type=marker,tag=dl_story_dugu_garden,limit=1] Tags","execute in douluo:tangmen_realm run data get entity @e[type=marker,tag=dl_story_dugu_garden,limit=2] Tags","execute in douluo:tangmen_realm run data get entity @e[type=marker,tag=dl_v130,limit=5] Tags","execute in douluo:tangmen_realm run say TEST_DIM","execute in douluo:tangmen_realm unless entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,tag=dl_v130,distance=..8] run say NEED_ENSURE"]:
    print(">>>",c)
    for l in send(c,0.6):
        if "has the following" in l or "TEST_DIM" in l or "NEED_ENSURE" in l or "No entity" in l or "Found no" in l: print(l)
p.stdin.write("stop\n"); p.stdin.flush(); time.sleep(2)
try:p.wait(8)
except:p.kill()

