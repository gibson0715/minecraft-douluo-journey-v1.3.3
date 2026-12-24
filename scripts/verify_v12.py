# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "verify_v12.log"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines=[]
def reader():
    with open(LOG,"w",encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader,daemon=True).start()
t0=time.time()
while time.time()-t0<120 and not any("Done (" in l for l in lines): time.sleep(0.5)
print("started", any("Done (" in l for l in lines), "secs", round(time.time()-t0,1))
def send(c,w=0.8):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
for c in [
 "datapack list enabled",
 "reload",
 "function douluo:gameplay/possess/buff",
 "function douluo:gameplay/mana/tick",
 "stop"]:
    send(c)
try: p.wait(timeout=40)
except Exception: p.kill()
print("exit", p.returncode)
errs=[l for l in lines if ("ERROR" in l or "Exception" in l or "Mixin" in l and "Error" in l)]
print("error_lines", len(errs))
for l in errs[:12]: print(l)
print("loaded_lines", [l for l in lines if "douluo-ui" in l or "Loading" in l and "mods" in l][:4])