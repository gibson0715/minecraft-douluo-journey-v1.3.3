# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "verify_v11.log"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines=[]
def reader():
    with open(LOG,"w",encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader,daemon=True).start()
t0=time.time()
while time.time()-t0<120 and not any("Done (" in l for l in lines): time.sleep(0.5)
print("started", any("Done (" in l for l in lines), "secs", round(time.time()-t0,1))
def send(c,w=0.8):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
for c in [
 "datapack list enabled",
 "scoreboard objectives list",
 "function douluo:v11/load",
 'summon minecraft:item_display 0 80 0 {Tags:["v11disp"],brightness:{block:15,sky:15},billboard:"center",view_range:4.0f,transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1f,1f,1f]},item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:5103}}}',
 "execute if entity @e[tag=v11disp] run say V11_DISPLAY_OK",
 "data get entity @e[tag=v11disp,limit=1] transformation",
 "stop"]:
    send(c)
try: p.wait(timeout=40)
except Exception: p.kill()
print("exit", p.returncode)
