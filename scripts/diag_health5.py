import subprocess, threading, time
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
def send(c,w=0.4):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
send("player v37bot spawn",1.0); time.sleep(1.0)
send("gamemode survival v37bot"); send("scoreboard players set v37bot dl_awakened 1"); send("scoreboard players set v37bot dl_power 99"); send("scoreboard players set v37bot dl_rings 9"); send("scoreboard players set v37bot dl_bone 0")
time.sleep(35)
send("data get entity v37bot Health"); send("data get entity v37bot foodLevel"); send("data get entity v37bot foodTickTimer"); send("stop",0.5)
try: p.wait(timeout=12)
except Exception: p.kill()
print("----DIAG----")
cur={}
for l in lines:
    if 'INFO]: ' not in l: continue
    s=l.split('INFO]: ')[-1]
    if s.startswith('#dh has'): cur['h']=s.split('has ')[1].split(' ')[0]
    elif s.startswith('#df has'): cur['f']=s.split('has ')[1].split(' ')[0]
    elif s.startswith('#dn has'): print(f"tick={s.split('has ')[1].split(' ')[0]:>5}  H={int(cur.get('h',0))/100:.2f}  foodTimer={cur.get('f')}")
    elif 'entity data' in s or 'logged in' in s: print(s)
