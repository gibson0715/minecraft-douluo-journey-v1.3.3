# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_sel_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(8)
def cmd(c, w=0.35):
    lines.append(">>> " + c)
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player mp1 spawn", 3.0)
cmd("summon minecraft:marker 0 100 0 {Tags:[\"mk_sel_test\"]}", 0.4)
cmd("execute in douluo:boss_arena run data get entity @e[tag=mk_sel_test,limit=1] Pos")
cmd("execute in douluo:tangmen_realm run data get entity @e[tag=mk_sel_test,limit=1] Pos")
cmd("execute in minecraft:the_nether run data get entity @e[tag=mk_sel_test,limit=1] Pos")
cmd("execute in minecraft:overworld run data get entity @e[tag=mk_sel_test,limit=1] Pos")
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
started = False
for l in lines:
    if "mk_sel_test" in l and l.startswith(">>>"): started = True
    if started: print(l[:180])