# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm_score2_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
def cmd(c, w=1.0):
    lines.append("### CMD: " + c)
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player dbgt spawn", 3.0)
cmd("gamemode survival dbgt", .5)
cmd("execute in douluo:tangmen_realm run tp dbgt -45.5 -16 -56.5 90 0", 1.0)
time.sleep(9)
cmd("execute as @a[name=dbgt] run scoreboard players set @s dl_tm_fight 1", .6)
cmd("execute as @a[name=dbgt] run scoreboard players get @s dl_tm_fight", .4)
cmd("execute as @a[name=dbgt] run say __AS_OK", .4)
cmd("execute as @a[scores={dl_tm_fight=1}] run say __MATCH1", .4)
cmd("execute in douluo:tangmen_realm if entity @a[scores={dl_tm_fight=1}] run say __MATCH3", .4)
cmd("execute as @a[name=dbgt] at @s run function douluo:gameplay/tangmen/start_trial", 1.2)
for i in range(6):
    cmd("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1] Health", .25)
    cmd("execute in douluo:tangmen_realm run data get entity @a[name=dbgt] Pos", .25)
    time.sleep(.3)
cmd("data get entity @a[name=dbgt] Pos", .3)
cmd("data get entity @a[name=dbgt] Health", .3)
cmd("execute as @a[name=dbgt] run scoreboard players get @s dl_tm_fight", .3)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines))