# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_ride.log"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
st = time.time()
while time.time()-st < 120 and not any("Done (" in l for l in lines): time.sleep(0.5)
def send(c, w=0.7):
    p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w)
send("execute in douluo:boss_arena run forceload add -8 -8 8 8", 1.0)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run douluo_beast spawn ghost_wolf", 1.2)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.4)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast_model,limit=1] Pos", 0.4)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].Pos", 0.4)
send("execute in douluo:boss_arena as @e[tag=dl_soulbeast] at @s run tp @s ~2 ~ ~", 0.6)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.4)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast_model,limit=1] Pos", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run kill @e[type=!minecraft:player]", 0.4)
send("stop", 0.6)
try: p.wait(timeout=30)
except Exception: p.kill()
for l in lines:
    if "entity data" in l or "ERROR" in l or "Exception" in l: print(l)