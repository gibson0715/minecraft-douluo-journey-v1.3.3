# -*- coding: utf-8 -*-
"""临时调试：确认 Bot/木桩位置、维度距离与 w1_s1 是否选中木桩"""
import re, subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v33_debug.log"
p = subprocess.Popen([JAVA, "-Ddouluo.boss.debug=true", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time()-start,1), flush=True)
time.sleep(6)
def send(cmd, wait=0.08):
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)
send("say @@DBG_START", 0.2)
send("gamerule doMobSpawning false", 0.1)
send("gamerule doMobLoot false", 0.1)
send("scoreboard objectives remove dl_dbg", 0.1)
send("scoreboard objectives add dl_dbg dummy", 0.1)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -24 -24 24 24", 1.2)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run fill -20 150 -20 20 150 20 minecraft:barrier", 0.3)
send("execute in douluo:boss_arena run fill -20 151 -20 20 158 20 minecraft:air", 0.3)
send("execute in douluo:boss_arena positioned 0.5 151 5.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
for k,v in [("dl_awakened",1),("dl_wuhun",1),("dl_power",99),("dl_cap",99),("dl_realm",9),("dl_joined",1),("dl_trigger",0),("dl_mana",218),("dl_rings",9),("dl_ring_bonus",0),("dl_xtg",1)]:
    send(f"scoreboard players set Bot {k} {v}", 0.04)
for i in range(1,10):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.03)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.03)
    send(f"scoreboard players set Bot dl_ringyr{i} 1", 0.03)
for s in range(1,11):
    send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.03)
send("scoreboard players enable Bot dl_trigger", 0.1)
send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.4)
send("execute in douluo:boss_arena run summon minecraft:cow 0.5 151 0.5 {NoAI:1b,Silent:1b,PersistenceRequired:1b,Tags:[\"dl_probe_dummy\"],Attributes:[{Name:\"minecraft:generic.max_health\",Base:1024.0d}],Health:1024.0f}", 0.4)
send("say @@POS_BOT", 0.1); send("data get entity Bot Pos", 0.2); send("data get entity Bot Dimension", 0.15); send("data get entity Bot Rotation", 0.15)
send("say @@POS_COW", 0.1); send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Pos", 0.2); send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Dimension", 0.15)
send("execute in douluo:boss_arena if entity @e[type=minecraft:cow,tag=dl_probe_dummy,distance=..7.3] run say @@NEAR73", 0.15)
send("execute in douluo:boss_arena if entity @e[type=minecraft:cow,tag=dl_probe_dummy,distance=..3.9] run say @@NEAR39", 0.1)
send("execute in douluo:boss_arena positioned 0.5 152.62 -0.1 if entity @e[type=minecraft:cow,tag=dl_probe_dummy,distance=..3.9] run say @@FWD39", 0.15)
send("say @@H0", 0.1); send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Health", 0.15)
send("execute as Bot run trigger dl_trigger set 41", 0.5)
send("say @@H1", 0.1); send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Health", 0.15)
send("say @@COWEFF", 0.1); send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] ActiveEffects", 0.15)
send("say @@COWPOS2", 0.1); send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Pos", 0.15)
send("say @@BOTEFF", 0.1); send("data get entity Bot ActiveEffects", 0.15)
send("say @@CD", 0.1); send("scoreboard players get Bot dl_cd_skill1", 0.15); send("scoreboard players get Bot dl_mana", 0.15)
send("stop", 1.0)
try: p.wait(timeout=120)
except Exception: p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ("@@", "following entity data", "Found no elements", "Test failed")):
        print(l[:300])