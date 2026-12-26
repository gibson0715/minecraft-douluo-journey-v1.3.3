# -*- coding: utf-8 -*-
"""调试：场外气场伤害为何不生效"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_dbg_arena_out.txt"
lines = []

p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)


def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))


threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 260 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
time.sleep(9.0)


def send(cmd, wait=0.4):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.6):
    return "\n".join(send(cmd, wait))


def hp():
    s = out("data get entity @a[tag=probe_p,limit=1] Health", 0.5)
    m = re.search(r"entity data: ([0-9.]+)f", s)
    return float(m.group(1)) if m else None


send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player mp4 spawn", 2.5)
time.sleep(1.0)
send("tag @a add probe_p", 0.3)
send("gamemode survival @a[tag=probe_p]", 0.2)

# 造地面并传送入场外 15 格
send("execute in douluo:god_realm run fill -50 -21 0 -46 -21 3 minecraft:stone", 0.5)
send("execute as @a[tag=probe_p] at @s in douluo:god_realm run tp @s -48.5 -20 1.5 0 0", 1.0)
print("DIM", out("execute as @a[tag=probe_p] run data get entity @s Dimension", 0.5))
print("POS", out("execute as @a[tag=probe_p] run data get entity @s Pos", 0.5))
print("SEL", out("execute as @a[tag=probe_p] positioned -48.5 -20 -16.5 run execute if entity @s[distance=13..] run say SEL_TRUE", 0.6))
print("HP0", hp())
print("DMG_DIRECT", out("execute as @a[tag=probe_p] run damage @s 3 minecraft:magic", 0.8))
print("HP1", hp())
print("ABILITIES", out("data get entity @a[tag=probe_p,limit=1] abilities", 0.5))
print("HURTTIME", out("data get entity @a[tag=probe_p,limit=1] HurtTime", 0.5))
print("ABSORB", out("data get entity @a[tag=probe_p,limit=1] AbsorptionAmount", 0.5))
print("INVULN", out("data get entity @a[tag=probe_p,limit=1] Invulnerable", 0.5))
print("SCORES", out("scoreboard players list @a[tag=probe_p]", 0.8))
print("EFFECTS", out("data get entity @a[tag=probe_p,limit=1] ActiveEffects", 0.6))
print("TRIAL", out("execute as @a[tag=probe_p] run scoreboard players get @s dl_god_trial", 0.4))

send("kill @a[tag=probe_p]", 0.3)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
