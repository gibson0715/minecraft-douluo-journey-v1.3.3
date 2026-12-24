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
def s(c, w=.6):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
s("player dbgt spawn", 2.2); time.sleep(1)
s("gamemode survival dbgt", .3)
s("scoreboard players set dbgt dl_power 99", .3)
s("execute in douluo:tangmen_realm run tp dbgt -45.5 -16 -56.5 90 0", .8)
s("execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]", .4)
s("execute in douluo:tangmen_realm positioned -56 -16 -56 run summon minecraft:vindicator ~ ~ ~ {Tags:[\"dbg_tm\"],PersistenceRequired:1b,Silent:1b,NoAI:0b}", .2)
s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dbg_tm,limit=1] Pos", .2)
s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dbg_tm,limit=1] Health", .2)
time.sleep(1.5)
s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dbg_tm,limit=1] Pos", .2)
s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dbg_tm,limit=1] Health", .2)
time.sleep(1.5)
s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dbg_tm,limit=1] Pos", .2)
s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dbg_tm,limit=1] Health", .2)
s("execute in douluo:tangmen_realm if block -56 -17 -56 air run say @@AIR", .2)
s("execute in douluo:tangmen_realm if block -45 -17 -56 air run say @@PLAYER_AIR", .2)
s("execute in douluo:tangmen_realm run data get entity dbgt Pos", .2)
s("execute in douluo:tangmen_realm run kill @e[tag=dbg_tm]", .2)
s("stop", .5)
try: p.wait(timeout=12)
except Exception: p.kill()
# print filtered outputs captured in `lines`? just print all lines matching
for l in lines:
    if any(k in l for k in ["dbgt", "dbg_tm", "AIR", "dbg_tm", "has the following entity data", "No entity", "Teleported", "Executed"]):
        print(l, flush=True)