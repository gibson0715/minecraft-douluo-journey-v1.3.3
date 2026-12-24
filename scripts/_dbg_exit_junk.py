# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
DP = SRV / "world" / "datapacks" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
enter = DP / "boss" / "_probe_enter.mcfunction"
enter.write_text("scoreboard players set #arena dl_arena_boss 5\ntag @s add dl_in_arena\nexecute in douluo:boss_arena run tp @s 0.5 26 0.5 0 0\nscoreboard players set #arena dl_arena_busy 1\n", encoding="utf-8")
lines = []
p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - t0, 1)); time.sleep(7)
def send(cmd, wait=0.35):
    i = len(lines); p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait); return lines[i:]
def q(cmd, w=0.4): return " || ".join(send(cmd, w))

send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5); time.sleep(0.8)
send("gamemode survival mp1", 0.2)
send("effect give mp1 resistance 9999 4", 0.2)
send("reload", 2.0)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("tag mp1 remove dl_in_arena", 0.2)
send("scoreboard players set mp1 dl_trigger 0", 0.2)
send("function douluo:gameplay/boss/arena_reset", 0.6)
send("execute as mp1 run function douluo:gameplay/boss/_probe_enter", 0.5)
print("BOSS BEFORE:", q("data get entity mp1 Dimension"), "||", q("data get entity mp1 Tags"), "||", q("scoreboard players get #arena dl_arena_boss"), "||", q("scoreboard players get #arena dl_arena_busy"))
send("scoreboard players set mp1 dl_trigger 900", 0.4); time.sleep(1.2)
print("BOSS AFTER:", q("data get entity mp1 Dimension"), "||", q("data get entity mp1 Pos"), "||", q("scoreboard players get #arena dl_arena_busy"))

# junk
send("tp mp1 100 40 100 0 0", 0.5); time.sleep(1.0)
send('summon minecraft:item 100.5 41 100.5 {Age:300s,Item:{id:"minecraft:oak_sapling",Count:1b}}', 0.2)
send('summon minecraft:item 102.5 41 100.5 {Age:5s,Item:{id:"minecraft:oak_sapling",Count:1b}}', 0.2)
time.sleep(0.2)
print("SAMPLE1:", q("execute at mp1 run data get entity @e[type=minecraft:item,distance=..12,sort=nearest,limit=1] Age", 0.4))
print("SAMPLE2:", q("execute at mp1 run data get entity @e[type=minecraft:item,distance=..12,sort=nearest,limit=1] Item.id", 0.4))
for sel in ["Age:200s..", "Age:..60s", "Age:5s..300s", "Age:5..300", "Age:200.."]:
    send("scoreboard players set #junkfound probe_obj 0", 0.15)
    send("execute at mp1 if entity @e[type=minecraft:item,distance=..12,nbt={%s}] run scoreboard players set #junkfound probe_obj 1" % sel, 0.25)
    print("SEL", sel, "=>", q("scoreboard players get #junkfound probe_obj", 0.35).split("has ")[-1][:20])
errs = [l for l in lines if "Failed" in l or "Unknown" in l or "error" in l.lower()]
print("ERRS:", errs[:5])
p.stdin.write("stop\n"); p.stdin.flush()
try: p.wait(timeout=30)
except Exception: p.kill()
try: enter.unlink()
except Exception: pass