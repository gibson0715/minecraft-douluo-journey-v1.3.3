# -*- coding: utf-8 -*-
"""围墙修复复测：先挖掉一段墙、清零完成标记并解除 forceload，再进战场触发重建，确认等待+强制加载后整圈恢复。"""
import subprocess, threading, time, shutil, math, re
from pathlib import Path
ROOT=Path(r"D:\Users\32088\桌面\mc")
SRV=ROOT/"work_gameplay"/"server_test"
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
src=ROOT/"work_gameplay"/"datapack"/"douluo_gameplay"
dst=SRV/"world"/"datapacks"/"douluo_gameplay"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(src,dst)
out=ROOT/"work_gameplay"/"probe_v1303_wall_out.txt"
lines=[]; f=out.open("w",encoding="utf-8")
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def reader():
    for l in p.stdout:
        s=l.rstrip("\n"); lines.append(s); f.write(s+"\n"); f.flush()
threading.Thread(target=reader,daemon=True).start()
t0=time.time()
while time.time()-t0<240 and not any("Done (" in l for l in lines): time.sleep(0.5)
print("started", any("Done (" in l for l in lines), round(time.time()-t0,1))
time.sleep(2)
def send(cmd, wait=0.4):
    i=len(lines); p.stdin.write(cmd+"\n"); p.stdin.flush(); time.sleep(wait); return lines[i:]
# 清掉西侧一段墙、标记与全部区块强制加载
send("scoreboard players set #awall_ver dl_tmp 0",0.3)
send("scoreboard players set #awall dl_tmp 0",0.3)
send("scoreboard players set #awall_wait dl_tmp 0",0.3)
send("scoreboard players set #awall_done dl_tmp 0",0.3)
send("execute in douluo:boss_arena run forceload remove -96 -96 95 95",0.4)
send("execute in douluo:boss_arena run fill -78 26 -2 -74 28 2 minecraft:air",0.4)
send("forceload add -16 -16 16 16",0.4)
send("player v37bot spawn",1.5); time.sleep(1.5)
send("execute in douluo:boss_arena run tp v37bot 0 30 0",0.5)
time.sleep(1.2)
print("after_enter:", send("scoreboard players get #awall dl_tmp",0.5))
print("wait_mid:", send("scoreboard players get #awall_wait dl_tmp",0.5))
time.sleep(8.5)
print("done:", send("scoreboard players get #awall_done dl_tmp",0.5))
print("wait_end:", send("scoreboard players get #awall_wait dl_tmp",0.5))
fl=send("execute in douluo:boss_arena run forceload query",0.8)
txt="\n".join(fl)
m=re.search(r"(\d+) force loaded chunks",txt)
print("forceload_count_after:", m.group(1) if m else txt[:160])
ok=0; bad=[]
for a in range(0,360,15):
    x=int(round(76*math.cos(math.radians(a)))); z=int(round(76*math.sin(math.radians(a))))
    o=send(f"execute in douluo:boss_arena if block {x} 26 {z} minecraft:polished_blackstone_bricks run say W2_{a}",0.22)
    if any(f"W2_{a}" in l for l in o): ok+=1
    else: bad.append((a,x,z))
print("WALL2_OK:",ok,"/24","missing:",bad[:5])
bad2=[l for l in lines if any(k in l for k in ("Error executing function","Unknown function","Parsing error","Could not parse","Failed to load function"))]
print("RUNTIME_BAD:",len(bad2)); print("\n".join(bad2[:5]))
send("stop",0.8)
try: p.wait(timeout=25)
except Exception: p.kill()
f.close()
