# -*- coding: utf-8 -*-
"""v21 探针：1.8.2 服务端启动 + 魂环常驻实体（SoulRingManager）生成/换档/消失 + 对话触发不崩。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v21.log"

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
while time.time() - start < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.5):
    print(">>>", cmd, flush=True)
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as ex:
        print("stdin err", ex)
    time.sleep(wait)


def count(label, selector):
    print("--- count", label, flush=True)
    send(f"execute in douluo:boss_arena store result score #cnt dl_probe if entity {selector}", 0.35)
    send("scoreboard players get #cnt dl_probe", 0.3)


send("gamerule doMobSpawning false", 0.2)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 32 32", 1.0)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.8)
send("execute as Bot run data get entity @s Pos", 0.4)
send("execute as Bot run data get entity @s Dimension", 0.4)

for cmd in [
    "scoreboard players set Bot dl_awakened 1",
    "scoreboard players set Bot dl_wuhun 6",
    "scoreboard players set Bot dl_rings 3",
    "scoreboard players set Bot dl_ring1 5",
    "scoreboard players set Bot dl_ring2 4",
    "scoreboard players set Bot dl_ring3 3",
    "scoreboard players set Bot dl_power 99",
    "scoreboard players set Bot dl_cap 99",
    "scoreboard players set Bot dl_realm 9",
    "scoreboard players set Bot dl_mana 218",
    "scoreboard players set Bot dl_mana_max 218",
    "scoreboard players set Bot dl_joined 1",
    "scoreboard players set Bot dl_trigger 0",
]:
    send(cmd, 0.1)

print("=== A. 开武魂 → 应生成 3 个魂环（CMD 4803/4804/4805 各 1） ===", flush=True)
send("tag Bot add dl_wuhun_on", 1.6)
count("rings total", "@e[type=minecraft:item_display,tag=dl_soul_ring]")
for c in (4803, 4804, 4805):
    count(f"cmd {c}", f"@e[type=minecraft:item_display,tag=dl_soul_ring,nbt={{item:{{tag:{{CustomModelData:{c}}}}}}}]")
send("data get entity @e[type=minecraft:item_display,tag=dl_soul_ring,limit=1,sort=nearest] Pos", 0.4)
send("data get entity @e[type=minecraft:item_display,tag=dl_soul_ring,limit=1,sort=nearest] Tags", 0.4)
send("data get entity @e[type=minecraft:item_display,tag=dl_soul_ring,limit=1,sort=nearest] view_range", 0.4)

print("=== B. 第 2 槽 4 万年 → 2 百年：应重建为 4803×2 + 4805×1 ===", flush=True)
send("scoreboard players set Bot dl_ring2 2", 1.3)
count("rings total", "@e[type=minecraft:item_display,tag=dl_soul_ring]")
for c in (4802, 4803, 4804, 4805):
    count(f"cmd {c}", f"@e[type=minecraft:item_display,tag=dl_soul_ring,nbt={{item:{{tag:{{CustomModelData:{c}}}}}}}]")

print("=== C. 关武魂 → 应清空 0 ===", flush=True)
send("tag Bot remove dl_wuhun_on", 0.9)
count("rings total", "@e[type=minecraft:item_display,tag=dl_soul_ring]")

print("=== D. 再开武魂 + rings=0 → 0 ===", flush=True)
send("scoreboard players set Bot dl_rings 0", 0.1)
send("tag Bot add dl_wuhun_on", 0.9)
count("rings total", "@e[type=minecraft:item_display,tag=dl_soul_ring]")
send("tag Bot remove dl_wuhun_on", 0.3)

print("=== E. 对话触发（假人无模组通道 → 应回退聊天，不崩） ===", flush=True)
send("scoreboard players set Bot dl_trigger 10", 1.5)

print("=== F. 召唤 Boss 验证 tickBoss 节流无异常 ===", flush=True)
send("execute in douluo:boss_arena positioned -18 26 -54 run summon minecraft:ravager ~ ~ ~ {Tags:[\"dl_boss\",\"dl_boss_titan_ape\"],CustomName:'{\"text\":\"测试泰坦巨猿\",\"color\":\"gold\",\"bold\":true}',CustomNameVisible:1b,Attributes:[{Name:\"minecraft:generic.max_health\",Base:340.0d}],Health:340.0f}", 0.6)
time.sleep(7.0)
count("boss models", "@e[type=minecraft:item_display,tag=dl_boss_model]")
count("mod fx", "@e[type=minecraft:item_display,tag=dl_mod_fx]")

print("=== 收尾 ===", flush=True)
send("player Bot kill", 0.4)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run forceload remove all", 0.3)
send("stop", 1.0)
try:
    p.wait(timeout=60)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====", flush=True)
keys = ["has the following score", "has the following entity data", "Can't keep up", "Bot",
        "ERROR", "Exception", "error", "Done (", "No entity", "That player", "dl-boss", "douluo-ui"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:240])