# -*- coding: utf-8 -*-
"""v17C 诊断：验证 execute in douluo:boss_arena 的实体选择范围是否只限 boss_arena。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v17c.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []


def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()


threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.5):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


time.sleep(3.0)
send("forceload query", 0.6)
send("scoreboard objectives add dl_dbg dummy", 0.2)
# 主世界放一个标记，竞技场放一个标记
send("execute in minecraft:overworld positioned 0 200 0 run summon minecraft:marker ~ ~ ~ {Tags:[\"probe_ow\"]}", 0.3)
send("execute in douluo:boss_arena positioned 0.5 26 14.5 run summon minecraft:marker ~ ~ ~ {Tags:[\"probe_ar\"]}", 0.3)
# 在 boss_arena 视角里数两个标记
send("execute in douluo:boss_arena store result score #ar_sees_ar dl_dbg if entity @e[tag=probe_ar]", 0.3)
send("scoreboard players get #ar_sees_ar dl_dbg", 0.3)
send("execute in douluo:boss_arena store result score #ar_sees_ow dl_dbg if entity @e[tag=probe_ow]", 0.3)
send("scoreboard players get #ar_sees_ow dl_dbg", 0.3)
# 在 overworld 视角里数两个标记
send("execute in minecraft:overworld store result score #ow_sees_ar dl_dbg if entity @e[tag=probe_ar]", 0.3)
send("scoreboard players get #ow_sees_ar dl_dbg", 0.3)
send("execute in minecraft:overworld store result score #ow_sees_ow dl_dbg if entity @e[tag=probe_ow]", 0.3)
send("scoreboard players get #ow_sees_ow dl_dbg", 0.3)
# 在 boss_arena 里 kill probe_ow，看主世界的标记是否被误杀
send("execute in douluo:boss_arena run kill @e[tag=probe_ow]", 0.5)
send("execute in minecraft:overworld store result score #ow_still dl_dbg if entity @e[tag=probe_ow]", 0.3)
send("scoreboard players get #ow_still dl_dbg", 0.3)
# 清理
send("kill @e[tag=probe_ow]", 0.2)
send("execute in douluo:boss_arena run kill @e[tag=probe_ar]", 0.2)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ("#ar_sees", "#ow_sees", "#ow_still", "Killed", "No entity", "force load", "Unknown", "ERROR", "Exception")):
        print(l[:500])