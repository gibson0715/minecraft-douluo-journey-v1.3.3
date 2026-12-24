# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "verify_v11_fx.log"
p = subprocess.Popen([JAVA, "-Xmx2G", "-Ddouluo.fxtest=true", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines=[]
def reader():
    with open(LOG,"w",encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader,daemon=True).start()
t0=time.time()
while time.time()-t0<120 and not any("Done (" in l for l in lines): time.sleep(0.5)
print("started", any("Done (" in l for l in lines))
def send(c,w=0.8):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
send("execute if entity @e[tag=dl_mod_fx] run say FX_ENTITY_OK", 1.5)
send("data get entity @e[tag=dl_mod_fx,limit=1] transformation", 0.8)
send("data get entity @e[tag=dl_mod_fx,limit=1] brightness", 0.8)
send("data get entity @e[tag=dl_mod_fx,limit=1] item", 0.8)
send("stop", 1.0)
try: p.wait(timeout=40)
except Exception: p.kill()
print("exit", p.returncode)
