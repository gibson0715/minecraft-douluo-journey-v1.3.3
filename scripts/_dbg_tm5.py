# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm5_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
def cmd(c, w=0.5):
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player mp1 spawn", 3.0)
cmd("gamemode survival mp1", .3)
cmd("effect give mp1 minecraft:resistance 9999 4", .3)
cmd("effect give mp1 minecraft:instant_health 1 10", .3)
cmd("player mp2 spawn", 3.0)
cmd("gamemode survival mp2", .3)
cmd("effect give mp2 minecraft:resistance 9999 4", .3)
cmd("effect give mp2 minecraft:instant_health 1 10", .3)
cmd("scoreboard players set mp1 dl_power 99", .2)
cmd("scoreboard players set mp2 dl_power 99", .2)
cmd("execute in minecraft:overworld run tp @a[name=mp1] 0.5 100 0.5", .5)
cmd("execute in douluo:tangmen_realm run tp @a[name=mp2] -40.5 -16 -56.5 90 0", .5)
time.sleep(9.0)
cmd("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 1.0)
cmd("effect give mp1 minecraft:resistance 9999 4", .2)
cmd("effect give mp2 minecraft:resistance 9999 4", .2)
cmd("effect give mp1 minecraft:instant_health 1 10", .2)
cmd("effect give mp2 minecraft:instant_health 1 10", .2)
for i in range(8):
    cmd("data get entity mp1 Health", .12)
    cmd("data get entity mp2 Health", .12)
    cmd("data get entity mp1 Pos", .12)
    cmd("data get entity mp2 Pos", .12)
    cmd("execute if score mp2 dl_tm_fight matches 1 run say __SCORE2", .12)
    cmd("execute if entity @e[type=vindicator,tag=dl_boss_tangmen_trial] run say __V", .12)
    cmd("execute in douluo:tangmen_realm run attribute @e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1] minecraft:generic.max_health get", .2)
    time.sleep(.4)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines))