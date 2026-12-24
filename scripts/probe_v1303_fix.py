# -*- coding: utf-8 -*-
"""V1.3.0 补丁专项：商人 144/145 分发 + Boss 战场整圈围墙（forceload 分帧）"""
import re, subprocess, threading, time, shutil, math
from pathlib import Path
ROOT=Path(r"D:\Users\32088\桌面\mc")
SRV=ROOT/"work_gameplay"/"server_test"
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
out=ROOT/"work_gameplay"/"probe_v1303_fix_out.txt"
lines=[]; p=None; f=out.open("w",encoding="utf-8")
def reader():
    for l in p.stdout:
        s=l.rstrip("\n"); lines.append(s); f.write(s+"\n"); f.flush()
def send(cmd, wait=0.4):
    i=len(lines)
    p.stdin.write(cmd+"\n"); p.stdin.flush(); time.sleep(wait)
    return lines[i:]
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
threading.Thread(target=reader,daemon=True).start()
t0=time.time()
while time.time()-t0<240 and not any("Done (" in l for l in lines): time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), round(time.time()-t0,1))
time.sleep(2)
# 加载错误 + 迁移
bad=[l for l in lines if any(k in l for k in ("Failed to load function","Parsing error","Could not parse","Unknown function","Error executing function")) and "douluo" in l]
print("LOAD_BAD:", len(bad)); print("\n".join(bad[:5]))
send("forceload add -16 -16 16 16",0.4)
send("player v37bot spawn",1.5)
time.sleep(2.0)
send("execute in douluo:boss_arena run tp v37bot 0 30 0",1.0)
time.sleep(9.0)  # 40 tick wait + 32 tick build + margin
print("awall:", send("scoreboard players get #awall dl_tmp",0.4))
print("wait:", send("scoreboard players get #awall_wait dl_tmp",0.4))
print("done:", send("scoreboard players get #awall_done dl_tmp",0.4))
print("forceload:", send("execute in douluo:boss_arena run forceload query",0.5))
ok=0; badp=[]
for a in range(0,360,15):
    x=int(round(76*math.cos(math.radians(a)))); z=int(round(76*math.sin(math.radians(a))))
    o=send(f"execute in douluo:boss_arena if block {x} 26 {z} minecraft:polished_blackstone_bricks run say WALL_{a}",0.22)
    if any(f"WALL_{a}" in l for l in o): ok+=1
    else: badp.append((a,x,z))
print("WALL_POINTS_OK:", ok, "/24", "missing:", badp[:8])
# 商人触发 144/145：验证分发执行与无错误
send("scoreboard players set v37bot dl_trigger 144",0.3)
o=send("execute as v37bot run function douluo:gameplay/player/trigger",0.8)
print("TRIGGER_144_OUT:", "\n".join([l for l in o if "dl_trigger" in l or "tellraw" in l or "Error" in l or "Executed" in l][-5:]))
print("TRIGGER_144_SCORE:", send("scoreboard players get v37bot dl_trigger",0.4))
send("scoreboard players set v37bot dl_trigger 145",0.3)
o=send("execute as v37bot run function douluo:gameplay/player/trigger",0.8)
print("TRIGGER_145_SCORE:", send("scoreboard players get v37bot dl_trigger",0.4))
bad2=[l for l in lines if any(k in l for k in ("Error executing function","Unknown function","Parsing error","Could not parse"))]
print("RUNTIME_BAD:", len(bad2)); print("\n".join(bad2[:5]))
send("stop",0.8)
try: p.wait(timeout=25)
except Exception: p.kill()
f.close()
