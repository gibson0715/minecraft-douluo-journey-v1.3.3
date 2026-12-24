# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout:
        lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(8)
def s(c, w=.15):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
s("player dbgt spawn", 2.2); time.sleep(1)
s("gamemode survival dbgt", .3)
s("scoreboard players set dbgt dl_power 99", .25)
s("execute in douluo:tangmen_realm run tp dbgt -45.5 -16 -56.5 90 0", .6)
time.sleep(9)
s("execute in douluo:tangmen_realm if block -56 -17 -56 minecraft:air run say TM_BLOCK_AIR", .15)
for c in ["scoreboard players set dbgt dl_tm_fight 1", "execute in douluo:tangmen_realm positioned -56 -16 -56 run function douluo:gameplay/tangmen/spawn_trial_boss"]:
    p.stdin.write(c + "\n")
p.stdin.flush(); time.sleep(0.1)
sel = "@e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1]"
for i in range(8):
    o = s(f"execute in douluo:tangmen_realm run data get entity {sel} Pos", .12) + s(f"execute in douluo:tangmen_realm run data get entity {sel} Health", .12)
    print("ITER", i, [x.split('] ',1)[-1] for x in o if 'entity data' in x or 'No entity' in x], flush=True)
    time.sleep(0.15)
s("scoreboard players set dbgt dl_tm_fight 0", .1)
s("execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]", .1)
s("stop", .4)
try: p.wait(timeout=12)
except Exception: p.kill()