# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm14_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
def cmd(c, w=0.3):
    lines.append(">>> " + c)
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player mp1 spawn", 3.0)
cmd("gamemode survival mp1", .3)
cmd("effect give mp1 minecraft:resistance 9999 4", .3)
cmd("scoreboard players set mp1 dl_power 99", .2)
cmd("execute in douluo:tangmen_realm run tp mp1 -40.5 -16 -56.5 90 0", .5)
time.sleep(8.0)
cmd("execute in douluo:tangmen_realm run kill @e[type=vindicator]", 0.2)
cmd("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 0.15)
# 立刻（不等 5s 的 second_tick）从控制台跨维度查询/击杀
cmd("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,limit=1] Pos", 0.15)
cmd("execute in douluo:boss_arena run data get entity @e[type=vindicator,limit=1] Pos", 0.15)
cmd("execute in minecraft:overworld run data get entity @e[type=vindicator,limit=1] Pos", 0.15)
cmd("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]", 0.3)
cmd("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,limit=1] Health", 0.2)
time.sleep(3)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines), "deaths", sum(1 for l in lines if "DLDBG]" in l))
started = False
for l in lines:
    if "start_trial" in l: started = True
    if started:
        print(l[:170])