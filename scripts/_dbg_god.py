import subprocess, threading, time, re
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
time.sleep(4)
def s(c,w=.6):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
s("player dbg spawn",2.5); time.sleep(1.5)
for c in ["scoreboard players set dbg dl_awakened 1","scoreboard players set dbg dl_power 99","scoreboard players set dbg dl_rings 9","scoreboard players set dbg dl_god_id 0","scoreboard players set dbg dl_god_done 0","scoreboard players set dbg dl_god 0"]: s(c,.4)
s("give dbg minecraft:bread 1",.5)
s("execute as dbg store result score #f1 dl_tmp run clear @s minecraft:bread 0",.8)
s("scoreboard players get #f1 dl_tmp",.6)
s("execute as dbg run function douluo:gameplay/god/ascend_food",1.2)
s("scoreboard players get dbg dl_god_done",.5)
s("scoreboard players get dbg dl_god_id",.5)
s("scoreboard players get dbg dl_god_skill",.5)
s("scoreboard players get dbg dl_ring10",.5)
s("attribute dbg minecraft:generic.max_health get",.5)
s("data get entity dbg Tags",.5)
s("stop",1)
time.sleep(2)
