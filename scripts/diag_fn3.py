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
time.sleep(2)
def send(c,w=0.6):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
for c in ["scoreboard players get #dn dl_tmp","reload","scoreboard players get #dn dl_tmp","player v37bot spawn","scoreboard players set v37bot dl_rings 9","scoreboard players set v37bot dl_power 99","scoreboard players set v37bot dl_awakened 1"]:
    out=send(c); print(">>",c); [print('  ',x.split('INFO]: ')[-1]) for x in out if 'INFO]' in x and ('has ' in x or 'Reload' in x or 'ERROR' in x or 'Failed' in x or 'logged' in x)][:5]
time.sleep(4)
out=send("scoreboard players get #dn dl_tmp"); print("after tick>>",[x.split('INFO]: ')[-1] for x in out if 'has ' in x or 'Error' in x][:3])
send("stop",0.5)
try: p.wait(timeout=10)
except Exception: p.kill()
