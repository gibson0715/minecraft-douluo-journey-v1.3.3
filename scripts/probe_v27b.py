# -*- coding: utf-8 -*-
"""v27b 调试探针：验证魂环属性命中（毒/力量）是否触发，以及命中后魂兽的 Motion / ActiveEffects / Health。"""
import threading
import time
from pathlib import Path
import subprocess

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v27b.log"

p = subprocess.Popen([JAVA, "-Ddouluo.boss.debug=true", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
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
time.sleep(6.0)


def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def get(tag, target, path, dim="douluo:boss_arena"):
    send(f"say @@GET {tag}", 0.08)
    send(f"execute in {dim} run data get entity {target} {path}", 0.3)


send("gamerule doMobSpawning false", 0.2)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.4)
send("scoreboard players set Bot dl_power 30", 0.08)
send("scoreboard players set Bot dl_awakened 1", 0.08)
send("scoreboard players set Bot dl_wuhun 6", 0.08)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.04)
    send(f"scoreboard players set Bot dl_ringyr{i} 0", 0.04)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.04)
send("scoreboard players set Bot dl_rings 0", 0.1)

# 1 环 3000 年 人面魔蛛（毒）
send("scoreboard players set Bot dl_rings 1", 0.08)
send("scoreboard players set Bot dl_ring1 3", 0.08)
send("scoreboard players set Bot dl_ringyr1 3000", 0.08)
send("scoreboard players set Bot dl_ringsp1 2", 0.08)
send("execute in douluo:boss_arena run effect give Bot minecraft:resistance 120 4 true", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn man_face_spider", 0.8)
send("execute in douluo:boss_arena positioned 0.5 26 3.0 run tp Bot 0.5 26 3.0", 0.3)
get("A_HP_BEFORE", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
get("A_FX_BEFORE", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "ActiveEffects")
get("A_MOTION_BEFORE", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Motion")
send("tag Bot add dl_caster", 0.1)
send("execute in douluo:boss_arena run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 0.5 minecraft:magic by Bot", 0.05)
get("A_HP_AFTER", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
get("A_FX_AFTER", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "ActiveEffects")
get("A_MOTION_AFTER", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Motion")
get("A_TARGET", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Brain")
send("tag Bot remove dl_caster", 0.1)

# 换成 力量 属性（泰坦巨猿 sp=17）
send("scoreboard players set Bot dl_ringsp1 17", 0.1)
send("execute in douluo:boss_arena run effect give Bot minecraft:resistance 120 4 true", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 3.0", 0.2)
send("execute in douluo:boss_arena run data merge entity @e[tag=dl_soulbeast,limit=1,sort=nearest] {Motion:[0.0,0.0,0.0]}", 0.15)
get("B_HP_BEFORE", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
send("tag Bot add dl_caster", 0.1)
send("execute in douluo:boss_arena run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 0.5 minecraft:magic by Bot", 0.05)
get("B_HP_AFTER", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
get("B_MOTION_AFTER", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Motion")
send("tag Bot remove dl_caster", 0.1)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.3)
send("stop", 0.5)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()

for l in lines:
    if "@@GET" in l or "has the following entity data" in l or "Applied" in l or "Failed" in l or "Exception" in l:
        print(l[:600])