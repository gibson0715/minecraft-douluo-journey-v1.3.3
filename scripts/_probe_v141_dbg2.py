# -*- coding: utf-8 -*-
"""V1.4.1 调试 2：检查全局 tick 链是否运转、dl_wuhun 是否被改写。"""
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v141_dbg2_out.txt"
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
send("tag mp4 remove dl_wuhun_on", 0.1)
show("tick1", "scoreboard players get #tick dl_tick", 0.5)
time.sleep(1.2)
show("tick2", "scoreboard players get #tick dl_tick", 0.5)
show("set wuhun", "scoreboard players set mp4 dl_wuhun 1", 0.3)
show("set awakened", "scoreboard players set mp4 dl_awakened 1", 0.3)
show("if wuhun==1 say", "execute as mp4 if score @s dl_wuhun matches 1 run say YES_wuhun1", 0.3)
show("run on", "execute as mp4 run function douluo:gameplay/wuhun/on", 0.4)
show("wuhun after on", "scoreboard players get mp4 dl_wuhun", 0.3)
show("combat after on", "scoreboard players get mp4 dl_combat", 0.3)
show("has tag?", "execute if entity @a[tag=dl_wuhun_on]", 0.3)
show("tag add", "tag mp4 add dl_wuhun_on", 0.2)
show("run wuhun/tick manually", "execute as mp4 run function douluo:gameplay/wuhun/tick", 0.4)
show("combat after manual tick", "scoreboard players get mp4 dl_combat", 0.3)
send("scoreboard players set mp4 dl_combat 0", 0.2)
time.sleep(2.2)
show("combat 2.2s later (tick loop alive?)", "scoreboard players get mp4 dl_combat", 0.3)
show("tick3", "scoreboard players get #tick dl_tick", 0.4)
show("has tag?", "execute if entity @a[tag=dl_wuhun_on]", 0.3)
show("wuhun now", "scoreboard players get mp4 dl_wuhun", 0.3)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")