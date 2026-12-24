# -*- coding: utf-8 -*-
"""只读诊断：复现玩家 99 级 9 环时生命恢复与生命提升效果续期行为（仅操作 server_test 测试存档）"""
import subprocess, threading, time
from pathlib import Path
ROOT=Path(r"D:\Users\32088\桌面\mc"); SRV=ROOT/"work_gameplay"/"server_test"
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
out=ROOT/"work_gameplay"/"diag_health_out.txt"; lines=[]; f=out.open("w",encoding="utf-8")
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def rd():
    for l in p.stdout:
        s=l.rstrip(); lines.append(s); f.write(s+"\n"); f.flush()
threading.Thread(target=rd,daemon=True).start()
t0=time.time()
while time.time()-t0<180 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(2)
def send(c,w=0.5):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return "\n".join(lines[i:])
send("player v37bot spawn",1.2); time.sleep(1.0)
send("gamemode survival v37bot",0.4)
send("scoreboard players set v37bot dl_awakened 1",0.2)
send("scoreboard players set v37bot dl_power 99",0.2)
send("scoreboard players set v37bot dl_rings 9",0.2)
send("data modify entity v37bot Health set value 20.0f",0.4)
time.sleep(1.2)
def info(tag):
    o1=send("data get entity v37bot Health",0.35)
    o2=send("attribute v37bot minecraft:generic.max_health get",0.35)
    o3=send("data get entity v37bot foodTickTimer",0.35)
    o4=send("data get entity v37bot foodSaturationLevel",0.35)
    print(tag, o1.splitlines()[-1] if o1 else "", "|", o2.splitlines()[-1] if o2 else "", "|", o3.splitlines()[-1] if o3 else "", "|", o4.splitlines()[-1] if o4 else "")
info("T+1s")
time.sleep(4.0); info("T+5s")
time.sleep(5.0); info("T+10s")
time.sleep(8.0); info("T+18s")
send("stop",0.8)
try: p.wait(timeout=20)
except Exception: p.kill()
f.close()
