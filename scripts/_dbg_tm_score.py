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
def s(c, w=.2):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return [x for x in lines[i:] if any(k in x for k in ["MATCH","SCORE","__","has ","No entity","Set [","Teleported","Executed","Entity data"])]
s("player dbgt spawn", 2.2); time.sleep(1)
s("gamemode survival dbgt", .3)
s("execute in douluo:tangmen_realm run tp @a[name=dbgt] -45.5 -16 -56.5 90 0", .6)
time.sleep(7)
for l in s("execute as @a[name=dbgt] run scoreboard players set @s dl_tm_fight 1", .2): print("A",l)
for l in s("execute as @a[name=dbgt] run scoreboard players get @s dl_tm_fight", .2): print("B",l)
for l in s("execute as @a[name=dbgt] run say __AS_OK", .15): print("C",l)
for l in s("execute as @a[scores={dl_tm_fight=1}] run say __MATCH1", .2): print("D",l)
for l in s("execute if entity @a[scores={dl_tm_fight=1}] run say __MATCH2", .2): print("E",l)
for l in s("execute in douluo:tangmen_realm if entity @a[scores={dl_tm_fight=1}] run say __MATCH3", .2): print("F",l)
for l in s("execute as @a[name=dbgt] at @s run function douluo:gameplay/tangmen/start_trial", 1.0): print("G",l)
time.sleep(1.0)
for i in range(3):
    for l in s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1] Health", .25): print("H",l)
    for l in s("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1] Pos", .25): print("I",l)
    time.sleep(.5)
s("scoreboard players set @a[name=dbgt] dl_tm_fight 0", .1)
s("stop", .4)
try: p.wait(timeout=12)
except Exception: p.kill()
