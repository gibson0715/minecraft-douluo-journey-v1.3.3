# -*- coding: utf-8 -*-
"""v25 探针：验证魂兽载体被挂 glowing 后会被模组在 ≤2 tick 内清除（不再出现原版生物透明轮廓）。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v25.log"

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
while time.time() - start < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - start, 1), flush=True)


def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def count(tag, selector):
    send("say @@COUNT " + tag)
    send("scoreboard players set #c dl_probe -1", 0.1)
    send("execute store result score #c dl_probe if entity " + selector, 0.15)
    send("scoreboard players get #c dl_probe", 0.2)


time.sleep(8.0)
send("say @@V25_START")
send("gamerule doMobSpawning false", 0.3)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("forceload add 0 0 31 31", 4.0)
send("execute in minecraft:overworld positioned 8 100 8 run douluo_beast spawn mandala_snake", 1.0)
count("BEAST", "@e[tag=dl_soulbeast]")
count("MODEL", "@e[tag=dl_soulbeast_model]")
send("say @@EFF_BEFORE")
send("data get entity @e[tag=dl_soulbeast,limit=1] ActiveEffects", 0.4)
# 模拟“魂技/外部命令”给魂兽载体挂 30s 发光
send("effect give @e[type=!minecraft:player,tag=dl_soulbeast] minecraft:glowing 30 0 true", 0.1)
send("say @@EFF_JUST_AFTER_GLOWING_CMD")
send("data get entity @e[tag=dl_soulbeast,limit=1] ActiveEffects", 0.4)
time.sleep(0.8)  # 至少经过 2 tick 的维护周期
send("say @@EFF_AFTER_MAINTENANCE")
send("data get entity @e[tag=dl_soulbeast,limit=1] ActiveEffects", 0.5)
count("BEAST_END", "@e[tag=dl_soulbeast]")
count("MODEL_END", "@e[tag=dl_soulbeast_model]")
send("say @@V25_DONE")
send("forceload remove 0 0 31 31", 0.3)
send("stop", 1.0)
try:
    p.wait(timeout=90)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

out = []
grab = False
pat = re.compile(r"@@|has -?\d+ \[dl_probe\]|ActiveEffects|glowing|invisibility|fire_resistance|Summoned|spawn", re.I)
for l in lines:
    if "@@EFF_" in l or "@@COUNT" in l:
        grab = True
    if pat.search(l) and ("@@V25" in l or grab or "dl_soulbeast" in l):
        print(l[:600])