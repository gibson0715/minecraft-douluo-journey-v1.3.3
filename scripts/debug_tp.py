# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]
p = subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=reader,daemon=True).start()
t0=time.time()
while time.time()-t0<120 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(3)
def send(cmd, w=0.5):
    i=len(lines); print(">>>",cmd); p.stdin.write(cmd+"\n"); p.stdin.flush(); time.sleep(w)
    for l in lines[i:]: print("   |",l)
for _ in range(60):
    send("say PING",0.25)
    if any("PING" in l for l in lines):
        break
    time.sleep(0.5)
send("forceload add -16 -16 16 16",0.4); send("fill -16 100 -16 16 100 16 minecraft:stone",0.4); send("setworldspawn 0 101 0",0.2)
send("player v36bot spawn",1.5); time.sleep(1.5)
while time.time()-t0<200 and not any("v36bot joined the game" in l for l in lines): time.sleep(0.3)
time.sleep(1)
send("gamemode creative v36bot",0.3)
send("tp v36bot 0 101 0",0.3)
send("scoreboard players add v36bot dl_seagod 0",0.2)
send("scoreboard players set v36bot dl_seagod 1",0.4)
send("data get entity v36bot Dimension",0.6)
send("execute as v36bot at v36bot in douluo:seagod_realm if score @s dl_seagod matches 1 run tp @s -32.5 -20 18.5 90 0",1.2)
send("data get entity v36bot Dimension",0.8)
send("execute as v36bot at @s if dimension douluo:seagod_realm run say CHK_IN_REALM",0.8)
send("execute as v36bot at @s if dimension minecraft:overworld run say CHK_OVERWORLD",0.8)
send("execute as v36bot at @s run say CHK_AT_SELF",0.8)
send("execute as v36bot at @s in douluo:seagod_realm run say CHK_IN_FROM_CONTEXT",0.8)
send("execute as v36bot at v36bot run function douluo:gameplay/seagod/enter",1.5)
send("data get entity v36bot Dimension",0.8)
send("execute as v36bot at @s if dimension douluo:seagod_realm run say CHK_AFTER_ENTER",0.8)
send("stop",1.5)
try: p.wait(timeout=22)
except Exception: p.kill()