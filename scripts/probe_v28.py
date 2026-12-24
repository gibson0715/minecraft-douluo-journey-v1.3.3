# -*- coding: utf-8 -*-
"""v28 探针（服务端 + Carpet 假人 Bot）：魂兽年份个体化
  T1 /douluo_beast spawn man_face_spider 128  → 名条含 128年（百年）、标签 dl_beast_year128 / agetier2、血量 30(=30×1.00)
     击杀 → 掉落魂环 dl_year=128 / dl_sp=2 / CustomModelData=2102 / 名称「百年魂环·人面魔蛛（128年）」
  T2 /douluo_beast spawn man_face_spider 2260 → 名条含 2,260年（千年）、标签 agetier3、血量 36(=30×1.20)
     击杀 → 掉落魂环 dl_year=2260 / CustomModelData=2103 / 名称「千年魂环·人面魔蛛（2,260年）」
     两枚魂环来自同一种魂兽、年份不同 → 档位/威力不同（128年 strength=4.5%  vs 2260年 strength=9.2%）
  T3 不指定年份自然生成 10 只人面魔蛛 → 每只都有自己的年份标签（60..3000），年份有差异
  T4 旧存档兼容：手工 summon 一只没有年份标签的魂兽 → 2 tick 内补上年份标签 + 名条 + 血量
  T5 吸收回归：把 T1 掉落的 128 年魂环塞给 Bot 吸收 → dl_ringyr1=128 / dl_ring1=2 / dl_ringsp1=2
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v28.log"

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
print("started", round(time.time() - start, 1), flush=True)
time.sleep(6.0)


def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def say(tag):
    send("say @@MARK " + tag, 0.1)


def get(tag, target, path, dim="douluo:boss_arena"):
    say(tag)
    send(f"execute in {dim} run data get entity {target} {path}", 0.3)


send("say @@V28_START", 0.3)
send("gamerule doMobSpawning false", 0.2)
send("gamerule doMobLoot true", 0.2)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 6.5", 0.4)
send("scoreboard players set Bot dl_awakened 1", 0.1)
send("scoreboard players set Bot dl_wuhun 6", 0.1)
send("scoreboard players set Bot dl_power 30", 0.1)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.04)
    send(f"scoreboard players set Bot dl_ringyr{i} 0", 0.04)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.04)
send("scoreboard players set Bot dl_rings 0", 0.1)

SEL = "@e[tag=dl_soulbeast,limit=1,sort=nearest]"
RINGSEL = '@e[type=minecraft:item,x=0,y=25,z=1,distance=..10,nbt={Item:{id:"minecraft:snowball"}},limit=1]'


def clear_drops():
    send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.15)
    send("execute in douluo:boss_arena run kill @e[type=minecraft:experience_orb]", 0.15)


def kill_spawned():
    send("execute in douluo:boss_arena run kill @e[tag=dl_soulbeast]", 0.25)


# ---------------- T1 指定年份：128 年人面魔蛛（百年） ----------------
clear_drops()
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn man_face_spider 128", 1.0)
get("T1_TAGS", SEL, "Tags")
get("T1_NAME", SEL, "CustomName")
get("T1_HP", SEL, "Health")
clear_drops()
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 9999 minecraft:out_of_world", 1.2)
say("T1_RING_COUNT")
send(f"execute in douluo:boss_arena store result score #c dl_probe if entity @e[type=minecraft:item,x=0,y=25,z=1,distance=..10,nbt={{Item:{{id:\"minecraft:snowball\"}}}}]", 0.15)
send("scoreboard players get #c dl_probe", 0.3)
get("T1_RING_YEAR", RINGSEL, "Item.tag.dl_year")
get("T1_RING_SP", RINGSEL, "Item.tag.dl_sp")
get("T1_RING_CMD", RINGSEL, "Item.tag.CustomModelData")
get("T1_RING_NAME", RINGSEL, "Item.tag.display.Name")
send("execute in douluo:boss_arena run data get entity @e[type=item,x=0,y=25,z=1,distance=..10,limit=1,sort=nearest] Item.tag.display.Lore[2]", 0.3)
clear_drops()

# ---------------- T2 指定年份：2260 年人面魔蛛（千年） ----------------
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn man_face_spider 2260", 1.0)
get("T2_TAGS", SEL, "Tags")
get("T2_NAME", SEL, "CustomName")
get("T2_HP", SEL, "Health")
clear_drops()
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 9999 minecraft:out_of_world", 1.2)
say("T2_RING_COUNT")
send(f"execute in douluo:boss_arena store result score #c dl_probe if entity @e[type=minecraft:item,x=0,y=25,z=1,distance=..10,nbt={{Item:{{id:\"minecraft:snowball\"}}}}]", 0.15)
send("scoreboard players get #c dl_probe", 0.3)
get("T2_RING_YEAR", RINGSEL, "Item.tag.dl_year")
get("T2_RING_SP", RINGSEL, "Item.tag.dl_sp")
get("T2_RING_CMD", RINGSEL, "Item.tag.CustomModelData")
get("T2_RING_NAME", RINGSEL, "Item.tag.display.Name")
clear_drops()

# ---------------- T3 不指定年份自然生成 10 只人面魔蛛 ----------------
for i in range(10):
    send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn man_face_spider", 0.5)
    say(f"T3_{i}_YEAR")
    send(f"execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1,sort=nearest] Tags", 0.28)
    kill_spawned()
clear_drops()

# ---------------- T4 旧存档兼容：没有年份标签的旧魂兽加载后自动补年份（主世界，tick 循环所在维度） ----------------
send("execute in minecraft:overworld run forceload add -16 -16 16 16", 0.6)
send('execute in minecraft:overworld positioned 0.5 120 0.5 run summon minecraft:spider 0.5 120 0.5 {Tags:["dl_soulbeast","dl_beast_key_man_face_spider","dl_beast_tier1"],PersistenceRequired:1b,NoAI:1b}', 1.0)
get("T4_TAGS", "@e[tag=dl_soulbeast,limit=1]", "Tags", dim="minecraft:overworld")
get("T4_NAME", "@e[tag=dl_soulbeast,limit=1]", "CustomName", dim="minecraft:overworld")
get("T4_HP", "@e[tag=dl_soulbeast,limit=1]", "Health", dim="minecraft:overworld")
send("execute in minecraft:overworld run kill @e[tag=dl_soulbeast]", 0.25)
send("execute in minecraft:overworld run kill @e[type=minecraft:item]", 0.15)
send("execute in minecraft:overworld run forceload remove -16 -16 16 16", 0.3)
clear_drops()

# ---------------- T5 吸收回归：128 年魂环 → Bot 第 1 环 ----------------
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.3)
send("scoreboard players set Bot dl_rings 0", 0.08)
send('execute in douluo:boss_arena run summon minecraft:snowball 0.5 28 1.5 {Item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2102,dl_year:128,dl_sp:2}}}', 0.15)
send("execute as Bot at @s run function douluo:gameplay/items/right_click", 0.5)
say("T5_RINGS")
send("scoreboard players get Bot dl_rings", 0.25)
say("T5_YEAR1")
send("scoreboard players get Bot dl_ringyr1", 0.25)
say("T5_TIER1")
send("scoreboard players get Bot dl_ring1", 0.25)
say("T5_SP1")
send("scoreboard players get Bot dl_ringsp1", 0.25)

# ---------------- T6 列表命令显示年份区间 ----------------
say("T6_LIST")
send("douluo_beast list", 0.4)

send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

text = "\n".join(lines)
print("\n===== MARKED LINES =====")
for l in lines:
    if any(k in l for k in ("@@MARK",)) or "has the following entity data" in l or "[dl_" in l \
            or "Failed to execute" in l or "Unknown or incomplete" in l \
            or "Failed to load function" in l or "Couldn't parse" in l or "Exception" in l \
            or "魂兽图鉴" in l or "已生成魂兽" in l \
            or ("Mixin" in l and ("error" in l.lower() or "Error" in l)):
        print(l[:400])

print("\n===== KEY CHECKS =====")
print("startup mixin errors:", len(re.findall(r"Mixin apply error|InvalidMixinException|MixinTransformerError", text)))
print("datapack load errors:", len(re.findall(r"Failed to load function|Couldn't parse", text)))
print("command failures:", len(re.findall(r"Unknown or incomplete command|Invalid command", text)))
print("exceptions in log:", len(re.findall(r"Exception", text)))