# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm_score4_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
def cmd(c, w=0.8):
    p.stdin.write("say ###" + c[:90].replace(" ", "_") + "\n" if False else c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player dbgt spawn", 3.0)
cmd("gamemode survival dbgt", .5)
cmd("execute in douluo:tangmen_realm run tp dbgt -45.5 -16 -56.5 90 0", 1.0)
time.sleep(9)
cmd("execute in douluo:tangmen_realm if block -56 -17 -56 minecraft:air run say __FLOOR_AIR", .4)
cmd("execute in douluo:tangmen_realm unless block -56 -17 -56 minecraft:air run say __FLOOR_SOLID", .4)
cmd("execute in douluo:tangmen_realm run data get block -56 -17 -56", .4)
cmd("execute in douluo:tangmen_realm run data get block -56 -16 -56", .4)
cmd("execute as @a[name=DBGT] at @s run function douluo:gameplay/tangmen/start_trial", .4)
for i in range(10):
    cmd("execute if entity @e[type=vindicator,tag=dl_boss_tangmen_trial] run say __V_GLOBAL", .12)
    cmd("execute in douluo:tangmen_realm if entity @e[type=vindicator,tag=dl_boss_tangmen_trial] run say __V_DIM", .12)
    cmd("execute if entity @a[scores={dl_tm_fight=1}] run say __A_SCORE1", .12)
    cmd("execute if score dbgt dl_tm_fight matches 1 run say __S_SCORE1", .12)
    cmd("data get entity @e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1] Pos", .12)
    time.sleep(.25)
cmd("execute in douluo:tangmen_realm run tp dbgt -45.5 -16 -56.5 90 0", .2)
cmd("data get entity dbgt Pos", .2)
cmd("execute if score dbgt dl_tm_fight matches 1 run say __LATE_SCORE1", .2)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines))
