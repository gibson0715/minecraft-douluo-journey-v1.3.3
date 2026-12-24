# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm9_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
def cmd(c, w=0.2):
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player mp1 spawn", 3.0)
cmd("gamemode survival mp1", .3)
cmd("scoreboard players set mp1 dl_power 99", .2)
cmd("execute in douluo:tangmen_realm run tp mp1 -40.5 -16 -56.5 90 0", .5)
time.sleep(9.0)
cmd("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 0.1)
time.sleep(0.3)
for c in [
    "execute in douluo:tangmen_realm if entity @a run say __T_ANY",
    "execute in douluo:tangmen_realm if entity @a[name=mp1] run say __T_MP1",
    "execute in douluo:tangmen_realm if entity @a[scores={dl_tm_fight=1}] run say __T_SCORE",
    "execute as @a[name=mp1] at @s if dimension douluo:tangmen_realm if score @s dl_tm_fight matches 1 run say __T_AS_SCORE",
    "execute as @a[name=mp1] run scoreboard players get @s dl_tm_fight",
    "execute in douluo:tangmen_realm if entity @e[type=!minecraft:player,tag=dl_boss_tangmen_trial] run say __T_BOSS",
]:
    cmd(c, 0.15)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines))
for l in lines:
    if "__T_" in l or "dl_tm_fight" in l:
        print(l[:170])