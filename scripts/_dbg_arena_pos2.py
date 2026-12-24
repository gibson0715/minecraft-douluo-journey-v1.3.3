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
def s(c, w=.25):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
s("scoreboard players set #arena dl_arena_busy 1", .2)
s("scoreboard players set #arena dl_arena_stage 0", .2)
s("player dbga spawn", 2.2); time.sleep(1)
s("gamemode survival dbga", .3)
s("effect give dbga minecraft:resistance 9999 4", .3)
for c in ["tag dbga add dl_in_arena", "execute in douluo:boss_arena run tp dbga 0.5 26 8.5 0 0"]:
    p.stdin.write(c + "\n")
p.stdin.flush(); time.sleep(1.0)
s("tag dbga list", .2)
s("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", .3)
s("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/spawn_tang_hao", .5)
for i in range(4):
    o1=s("execute in douluo:boss_arena run data get entity @e[type=vindicator,tag=dl_boss_tang_hao,limit=1] Pos", .2)
    o2=s("execute in douluo:boss_arena run data get entity @e[type=vindicator,tag=dl_boss_tang_hao,limit=1] Health", .2)
    o3=s("tag dbga list", .15)
    o4=s("data get entity dbga Pos", .15)
    for l in o1+o2+o3+o4:
        if any(k in l for k in ["has the following", "tags:", "No entity"]): print(i, l, flush=True)
    time.sleep(0.5)
s("scoreboard players set #arena dl_arena_busy 0", .2)
s("stop", .4)
try: p.wait(timeout=12)
except Exception: p.kill()