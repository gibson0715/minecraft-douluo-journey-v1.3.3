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
def send(cmd, w=0.6):
    i=len(lines); print(">>>",cmd); p.stdin.write(cmd+"\n"); p.stdin.flush(); time.sleep(w)
    for l in lines[i:]:
        if any(k in l for k in ("ZOMBIE","Z1","Z2","Z3","Z4","Z5","Z6","Summoned","entity data","No entity","Killed","slain","shot","burn","fell","died","joined")):
            print("   |",l)
for _ in range(60):
    send("say PING",0.25)
    if any("PING" in l for l in lines):
        break
    time.sleep(0.5)
send("forceload add -16 -16 16 16",0.4)
send("fill -16 100 -16 16 100 16 minecraft:stone",0.4)
send("setworldspawn 0 101 0",0.3)
send("gamerule doDaylightCycle false",0.3)
send("time set midnight",0.3)
send("player v36bot spawn",1.2)
while not any("v36bot joined the game" in l for l in lines): time.sleep(0.3)
time.sleep(1.2)
send("gamemode creative v36bot",0.3)
send("tp v36bot 0 101 0",0.4)
send("kill @e[type=minecraft:zombie,tag=probe_z]",0.3)
send('summon minecraft:zombie 5 101 0 {Tags:["probe_z"],NoAI:1b,PersistenceRequired:1b}',0.5)
send("data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] Health",0.5)
send("execute as v36bot at v36bot run function douluo:gameplay/shalu/hundred",0.7)
send("execute if entity @e[type=minecraft:zombie,tag=probe_z] run say ZOMBIE_Z1_after_hundred",0.5)
send("data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] Health",0.5)
send("execute as v36bot at v36bot run function douluo:gameplay/shalu/killing_domain_aura",0.6)
send("execute if entity @e[type=minecraft:zombie,tag=probe_z] run say ZOMBIE_Z2_after_aura",0.5)
send("data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] ActiveEffects",0.5)
time.sleep(1.5)
send("execute if entity @e[type=minecraft:zombie,tag=probe_z] run say ZOMBIE_Z3_later",0.5)
send("data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] Health",0.5)
send("execute as v36bot at v36bot run function douluo:gameplay/boss/reward_tang_chen",0.7)
send('summon minecraft:zombie 14 101 0 {Tags:["probe_z"],NoAI:1b,PersistenceRequired:1b}',0.5)
send("execute as v36bot at v36bot run function douluo:gameplay/shalu/killing_domain_aura",0.6)
send("data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] ActiveEffects",0.6)
send("execute if entity @e[type=minecraft:zombie,tag=probe_z] run say ZOMBIE_Z4_awaken",0.5)
time.sleep(1.5)
send("execute if entity @e[type=minecraft:zombie,tag=probe_z] run say ZOMBIE_Z5_awaken_later",0.5)
send("stop",1.2)
try: p.wait(timeout=22)
except Exception: p.kill()