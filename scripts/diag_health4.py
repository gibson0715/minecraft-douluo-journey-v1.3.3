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
while time.time()-t0<180 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(1)
def send(c,w=0.35):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
send("datapack list"); send("gamerule doMobSpawning false"); send("player v37bot spawn",0.8); time.sleep(1)
send("gamemode survival v37bot"); send("scoreboard players set v37bot dl_awakened 1"); send("scoreboard players set v37bot dl_power 99"); send("scoreboard players set v37bot dl_rings 9"); send("scoreboard players set v37bot dl_bone 0")
send("data modify entity v37bot Health set value 41.0f")
print("BOT READY", flush=True)
time.sleep(14)
send("data get entity v37bot Pos"); send("data get entity v37bot Air"); send("data get entity v37bot Fire"); send("data get entity v37bot HurtTime")
send("stop",0.5)
try: p.wait(timeout=12)
except Exception: p.kill()
print("----DIAG----")
for l in lines:
    if 'has ' in l and ('#dh' in l or '#df' in l or '#dd' in l or '#dn' in l): print(l.split('INFO]: ')[-1])
    if 'Pos' in l or 'Air' in l or 'Fire' in l or 'HurtTime' in l or 'logged in' in l: print(l.split('INFO]: ')[-1])

