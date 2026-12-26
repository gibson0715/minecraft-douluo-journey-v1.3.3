# -*- coding: utf-8 -*-
"""调试2：/damage 在本服是否生效；神域是否自动回血"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_dbg_arena2_out.txt"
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


def hp(sel="@a[tag=probe_p,limit=1]"):
    s = out(f"data get entity {sel} Health", 0.5)
    m = re.search(r"entity data: ([0-9.]+)f", s)
    return float(m.group(1)) if m else None


send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player mp4 spawn", 2.5)
time.sleep(1.0)
send("tag @a add probe_p", 0.3)
send("gamemode survival @a[tag=probe_p]", 0.2)

# 1) 对僵尸用 /damage 是否生效
send("execute at @a[tag=probe_p] run summon minecraft:zombie ~ ~ ~ {Tags:[\"dbg_z\"],NoAI:1b,PersistenceRequired:1b}", 0.8)
print("Z_HP0", out("data get entity @e[tag=dbg_z,limit=1] Health", 0.4))
print("Z_DMG", out("damage @e[tag=dbg_z,limit=1] 5 minecraft:magic", 0.8))
print("Z_HP1", out("data get entity @e[tag=dbg_z,limit=1] Health", 0.4))

# 2) 主世界对玩家 /damage
print("OW_HP0", hp())
print("OW_DMG", out("damage @a[tag=probe_p,limit=1] 5 minecraft:magic", 0.8))
print("OW_HP1", hp())

# 3) 神域内对玩家 /damage
send("execute in douluo:god_realm run fill -50 -21 0 -46 -21 3 minecraft:stone", 0.5)
send("execute as @a[tag=probe_p] at @s in douluo:god_realm run tp @s -48.5 -20 1.5 0 0", 1.0)
print("GR_HP0", hp())
print("GR_DMG", out("damage @a[tag=probe_p,limit=1] 5 minecraft:magic", 0.8))
print("GR_HP1", hp())

# 4) 神域内直接压低血量，看是否自动回血
send("data modify entity @a[tag=probe_p,limit=1] Health set value 8f", 0.3)
print("GR_SET8", hp())
time.sleep(2.0)
print("GR_AFTER2S", hp())
time.sleep(2.0)
print("GR_AFTER4S", hp())

send("kill @a[tag=probe_p]", 0.3)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
