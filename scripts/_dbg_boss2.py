import subprocess, threading, time
from pathlib import Path
SRV=Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
lines=[]
def rd():
    for l in p.stdout:
        lines.append(l.rstrip()); print(l.rstrip(), flush=True)
threading.Thread(target=rd,daemon=True).start()
t=time.time()
while time.time()-t<240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(8)
def s(c,w=.8):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
s("player dbgz spawn",2.5); time.sleep(1)
s("gamemode survival dbgz",.4)
s("effect give dbgz minecraft:resistance 9999 4",.3)
s("execute in minecraft:overworld run tp dbgz -1800 72 540 0 0",.6)
s("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]",.5)
s("execute in minecraft:overworld run kill @e[tag=dl_boss_model_tang_hao]",.4)
s("execute in minecraft:overworld run kill @e[tag=dl_boss_anchor_tang_hao]",.4)
s("execute in minecraft:overworld positioned -1770 72 540 run function douluo:gameplay/boss/spawn_tang_hao",.5)
s("attribute @e[type=minecraft:vindicator,tag=dl_boss_tang_hao,limit=1] minecraft:generic.max_health get",.5)
s("data get entity @e[type=minecraft:vindicator,tag=dl_boss_tang_hao,limit=1] Health",.5)
time.sleep(3)
s("attribute @e[type=minecraft:vindicator,tag=dl_boss_tang_hao,limit=1] minecraft:generic.max_health get",.5)
s("data get entity @e[type=minecraft:vindicator,tag=dl_boss_tang_hao,limit=1] Health",.5)
s("data get entity @e[type=minecraft:vindicator,tag=dl_boss_tang_hao,limit=1] Attributes",.5)
s("stop",1); time.sleep(2)
try: p.wait(timeout=15)
except Exception: p.kill()
