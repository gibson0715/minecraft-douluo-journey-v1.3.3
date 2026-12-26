# -*- coding: utf-8 -*-
"""调试3：dl_in_dialog 是否导致玩家免伤；神域场外扣血复测"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_dbg_arena3_out.txt"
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
print("TAGS", out("data get entity @a[tag=probe_p,limit=1] Tags", 0.5))

send("tag @a[tag=probe_p] remove dl_in_dialog", 0.3)
print("DMG_AFTER_CLEAR", out("damage @a[tag=probe_p,limit=1] 3 minecraft:magic", 0.8))
print("HP1", hp())

# 神域场外
send("execute in douluo:god_realm run fill -50 -21 0 -46 -21 3 minecraft:stone", 0.5)
send("execute as @a[tag=probe_p] at @s in douluo:god_realm run tp @s -48.5 -20 1.5 0 0", 1.0)
send("tag @a[tag=probe_p] remove dl_in_dialog", 0.2)
print("HP2", hp())
time.sleep(3.0)
print("HP3_AFTER_3S", hp())
print("SET8", out("data modify entity @a[tag=probe_p,limit=1] Health set value 8f", 0.4))
time.sleep(1.5)
print("HP4_AFTER_SET8", hp())

send("kill @a[tag=probe_p]", 0.3)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
