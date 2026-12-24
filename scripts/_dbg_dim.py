# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_dim_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(8)
def cmd(c, w=0.4):
    lines.append(">>> " + c)
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("execute in douluo:tangmen_realm positioned -56 -16 -56 run summon minecraft:marker ~ ~ ~ {Tags:[\"dbgmk\"]}")
cmd("execute in douluo:boss_arena positioned 0 26 0 run summon minecraft:marker ~ ~ ~ {Tags:[\"dbgmk2\"]}")
cmd("execute in douluo:boss_arena run kill @e[tag=dbgmk]")
cmd("execute in douluo:tangmen_realm run kill @e[tag=dbgmk2]")
cmd("execute in minecraft:overworld run kill @e[tag=dbgmk]")
cmd("execute in douluo:tangmen_realm run kill @e[tag=dbgmk]")
cmd("execute in douluo:boss_arena run kill @e[tag=dbgmk2]")
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines))
for l in lines:
    if l.startswith(">>>") or "Killed" in l or "No entity" in l or "Unknown dimension" in l or "ERROR" in l or "error" in l.lower():
        print(l[:200])