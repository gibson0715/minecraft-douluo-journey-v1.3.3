import subprocess, threading, time
from pathlib import Path
ROOT=Path(r"D:\Users\32088\桌面\mc"); SRV=ROOT/"work_gameplay"/"server_test"
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]
p=subprocess.Popen([JAVA,"-Xmx2G","-jar","fabric-server-launch.jar","nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd,daemon=True).start()
t0=time.time()
while time.time()-t0<180 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(2)
def send(c,w=0.35):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return [x for x in lines[i:] if 'Server thread' in x]
send("player v37bot spawn",1.0); time.sleep(1.0)
send("gamemode survival v37bot"); send("scoreboard players set v37bot dl_awakened 1"); send("scoreboard players set v37bot dl_power 99"); send("scoreboard players set v37bot dl_rings 9"); send("scoreboard players set v37bot dl_bone 0")
send("data modify entity v37bot Health set value 20.0f",0.5); time.sleep(0.8)
for k in range(0,13):
    o=send("data get entity v37bot Health",0.3)
    print(f"t={k*3:2d}s", o[-1].split('data:')[-1].strip() if o else '?', flush=True)
    time.sleep(2.7)
send("stop",0.6)
try: p.wait(timeout=15)
except Exception: p.kill()
