import subprocess, threading, time, re
from pathlib import Path
SRV=Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd,daemon=True).start()
t0=time.time()
while time.time()-t0<120 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(1)
def send(c,w=0.35):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
send("player v37bot spawn",1.0); time.sleep(1.0)
send("gamemode survival v37bot"); send("scoreboard players set v37bot dl_awakened 1"); send("scoreboard players set v37bot dl_power 99"); send("scoreboard players set v37bot dl_rings 9"); send("scoreboard players set v37bot dl_bone 0")
time.sleep(32)
send("data get entity v37bot Health"); send("data get entity v37bot foodTickTimer"); send("stop",0.5)
try: p.wait(timeout=12)
except Exception: p.kill()
print("----DIAG----")
prev=None; cnt=0
for l in lines:
    m=re.search(r'\[(\d\d:\d\d:\d\d)\] .*\[Server\] H=([\d.]+)', l)
    if m:
        h=m.group(2); cnt+=1
        if h!=prev: print(m.group(1), h); prev=h
    elif 'entity data' in l: print(l.split('INFO]: ')[-1])
print('events',cnt)
