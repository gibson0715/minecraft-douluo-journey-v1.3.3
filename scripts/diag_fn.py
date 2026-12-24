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
def send(c,w=0.6):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
for c in ["scoreboard objectives list","scoreboard players add #dn dl_tmp 1","scoreboard players get #dn dl_tmp","data get entity v37bot Health","function tmpdiag:tick","scoreboard players get #dn dl_tmp","stop"]:
    out=send(c,0.7); print(">>",c); [print('  ',x.split('INFO]: ')[-1]) for x in out if 'INFO]' in x or 'ERROR' in x or 'WARN' in x][:8]
try: p.wait(timeout=12)
except Exception: p.kill()
