# -*- coding: utf-8 -*-
"""V1.4.1 调试：查明 wuhun/on 执行后 dl_wuhun_on 标签与 dl_combat 数值。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v141_dbg_out.txt"
lines = []

p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
threading.Thread(target=lambda: [lines.append(l.rstrip("\n")) for l in p.stdout], daemon=True).start()
t0 = time.time()
while time.time() - t0 < 260 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
time.sleep(8.0)


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def show(label, cmd, wait=0.4):
    r = send(cmd, wait)
    print(f"--- {label}: {cmd}")
    for x in r:
        print("   ", x[:240])


send("gamerule sendCommandFeedback true", 0.2)
send("player mp4 spawn", 2.5)
time.sleep(0.8)
send("gamemode survival @a[tag=probe_p]", 0.3)
send("tag mp4 remove dl_absorbing", 0.1)
send("tag mp4 remove dl_god_ring_pending", 0.1)
send("tag mp4 remove dl_god_asura", 0.1)
send("tag mp4 remove dl_wuhun_on", 0.1)
show("set awakened", "scoreboard players set mp4 dl_awakened 1", 0.3)
show("set wuhun", "scoreboard players set mp4 dl_wuhun 1", 0.3)
show("set power", "scoreboard players set mp4 dl_power 20", 0.3)
show("get wuhun", "scoreboard players get mp4 dl_wuhun", 0.4)
show("get combat before", "scoreboard players get mp4 dl_combat", 0.3)
show("run on", "execute as mp4 run function douluo:gameplay/wuhun/on", 0.15)
show("get combat right after", "scoreboard players get mp4 dl_combat", 0.1)
show("tags right after", "data get entity mp4 Tags", 0.15)
time.sleep(1.5)
show("get combat 1.5s later", "scoreboard players get mp4 dl_combat", 0.3)
show("tags 1.5s later", "data get entity mp4 Tags", 0.3)
show("run on_weapon_1 directly", "execute as mp4 run function douluo:gameplay/wuhun/on_weapon_1", 0.3)
show("tags after on_weapon_1", "data get entity mp4 Tags", 0.3)
show("get combat after on_weapon_1", "scoreboard players get mp4 dl_combat", 0.3)
time.sleep(1.5)
show("get combat 1.5s later", "scoreboard players get mp4 dl_combat", 0.3)
show("tags 1.5s later", "data get entity mp4 Tags", 0.3)
show("use once (space syntax)", "player mp4 use once", 0.5)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")