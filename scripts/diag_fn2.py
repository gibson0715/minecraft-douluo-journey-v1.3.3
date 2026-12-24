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
def send(c,w=0.5):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return [x.split('INFO]: ')[-1] for x in lines[i:] if 'INFO]' in x]
send("player v37bot spawn",1.2); time.sleep(1.2)
send("gamemode survival v37bot"); send("scoreboard players set v37bot dl_awakened 1"); send("scoreboard players set v37bot dl_power 99"); send("scoreboard players set v37bot dl_rings 9"); send("scoreboard players set v37bot dl_bone 0"); send("data modify entity v37bot Health set value 41.0f")
for k in range(6):
    out=send("function tmpdiag:tick",0.4)
    h=send("scoreboard players get #dh dl_tmp",0.3)
    f=send("scoreboard players get #df dl_tmp",0.3)
    d=send("scoreboard players get #dd dl_tmp",0.3)
    print(k, [x for x in out if 'Executed' in x or 'Error' in x or 'Failed' in x or 'While' in x][:3], h[-2:], f[-2:], d[-2:], flush=True)
    time.sleep(1.0)
send("data get entity v37bot Pos"); send("stop",0.5)
try: p.wait(timeout=10)
except Exception: p.kill()
