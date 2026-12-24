# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def rd():
    for l in p.stdout: lines.append(l.rstrip("\n"))
threading.Thread(target=rd,daemon=True).start()
t0=time.time()
while time.time()-t0<150 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(2.5)
def send(cmd,w=0.4,show=True):
    i=len(lines); p.stdin.write(cmd+"\n"); p.stdin.flush(); time.sleep(w)
    if show:
        print(">>>",cmd)
        for l in lines[i:]: print("  |",l[:400])
    return lines[i:]
send("player v36bot spawn",1.2)
send("gamemode creative v36bot",0.3)
send("clear v36bot",0.3)
send("scoreboard players set v36bot dl_awakened 1",0.2)
send("scoreboard players set v36bot dl_seagod 9",0.2)
send("execute as v36bot at v36bot run function douluo:gameplay/seagod/pass_9",1.2)
send("clear v36bot minecraft:heart_of_the_sea 0",0.4)
send("clear v36bot minecraft:netherite_helmet 0",0.4)
send("clear v36bot minecraft:snowball{CustomModelData:2201} 0",0.4)
send("clear v36bot minecraft:snowball{CustomModelData:2217} 0",0.4)
send("clear v36bot minecraft:snowball{CustomModelData:2218} 0",0.4)
send("stop",0.8,False); time.sleep(2); p.kill()