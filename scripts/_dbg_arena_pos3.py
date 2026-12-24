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
def s(c, w=.22):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
def out(o, keys=("has the following", "tags:", "No entity", "dl_arena", "Set [", "Teleported")):
    for l in o:
        if any(k in l for k in keys): print(l, flush=True)
s("scoreboard players set #arena dl_arena_stage 0", .2)
s("scoreboard players set #arena dl_arena_timer 0", .2)
s("scoreboard players set #arena dl_arena_busy 1", .2)
s("player mp1 spawn", 2.2); time.sleep(1)
s("gamemode survival mp1", .3); s("effect give mp1 minecraft:resistance 9999 4", .25)
s("player mp2 spawn", 2.2); time.sleep(1)
s("gamemode survival mp2", .3); s("effect give mp2 minecraft:resistance 9999 4", .25)
for c in ["tag mp1 add dl_in_arena", "execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", "tag mp2 add dl_in_arena", "execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0"]:
    p.stdin.write(c + "\n")
p.stdin.flush(); time.sleep(1)
out(s("tag mp1 list", .15)); out(s("tag mp2 list", .15))
out(s("scoreboard players get #arena dl_arena_busy", .12))
out(s("scoreboard players get #arena dl_arena_stage", .12))
time.sleep(4)
out(s("tag mp1 list", .15)); out(s("tag mp2 list", .15))
out(s("scoreboard players get #arena dl_arena_busy", .12))
s("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", .3)
out(s("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/spawn_tang_hao", .6), ("Executed", "No entity"))
for i in range(3):
    out(s("execute in douluo:boss_arena run data get entity @e[type=vindicator,tag=dl_boss_tang_hao,limit=1] Health", .2))
    out(s("execute in douluo:boss_arena run data get entity @e[type=vindicator,tag=dl_boss_tang_hao,limit=1] Pos", .2))
    out(s("data get entity mp2 Pos", .2), ("has the following", "No entity"))
    time.sleep(.4)
s("scoreboard players set #arena dl_arena_busy 0", .2)
s("stop", .4)
try: p.wait(timeout=12)
except Exception: p.kill()