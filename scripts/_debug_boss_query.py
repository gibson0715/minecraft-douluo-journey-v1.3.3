# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "debug_boss_query.log"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
time.sleep(8)
def send(c, w=0.35):
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
send("gamerule doMobSpawning false")
send("player Bot kill", 0.3)
send("execute in minecraft:overworld run forceload add -24 -24 24 24", 1.0)
send("execute in minecraft:overworld positioned 0.5 151 0.5 run kill @e[type=!minecraft:player,distance=..40]")
send("execute in minecraft:overworld run fill -20 150 -20 20 150 20 minecraft:barrier")
send("execute in minecraft:overworld run fill -20 151 -20 20 160 20 minecraft:air")
send('execute in minecraft:overworld run summon minecraft:armor_stand 0.5 151 5.5 {Tags:["dl_probe_exec"],NoGravity:1b,NoBasePlate:1b,Invulnerable:1b,Rotation:[180f,0f]}', 0.4)
send("say @@X_START")
send("execute in minecraft:overworld positioned 0.5 151 5.5 run function douluo:gameplay/boss/spawn_yan")
send("execute in minecraft:overworld if entity @e[type=!minecraft:player,tag=dl_boss_yan] run say @@X1_IF")
send("execute in minecraft:overworld run data get entity @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] Health")
send("execute in minecraft:overworld run attribute @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] minecraft:generic.max_health get")
send("execute in minecraft:overworld run data get entity @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] Health")
send("execute in minecraft:overworld run data get entity @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] Pos")
send("say @@X_MID")
time.sleep(0.5)
send("execute in minecraft:overworld if entity @e[type=!minecraft:player,tag=dl_boss_yan] run say @@X2_IF_AFTER_HALF")
send("execute in minecraft:overworld run data get entity @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] Health")
time.sleep(1.0)
send("execute in minecraft:overworld if entity @e[type=!minecraft:player,tag=dl_boss_yan] run say @@X3_IF_AFTER_1S")
send("execute in minecraft:overworld run data get entity @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] Health")
send("execute in minecraft:overworld run data get entity @e[type=!minecraft:player,tag=dl_boss_yan,limit=1] Health")
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_boss_yan]")
send("execute in minecraft:overworld if entity @e[type=!minecraft:player,tag=dl_boss_yan] run say @@X4_STILL_AFTER_KILL")
send("say @@X_END")
time.sleep(0.4)
send("stop", 1.0)
try: p.wait(timeout=120)
except Exception: p.kill()
txt = "\n".join(lines)
i = txt.find("@@X_START")
print(txt[i-120:i+2200])
