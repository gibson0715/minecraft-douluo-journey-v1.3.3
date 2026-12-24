# -*- coding: utf-8 -*-
"""v27 探针（服务端 + Carpet 假人 Bot）：
  T1 吸收带年份魂环：千年·人面魔蛛(1200年) → 记录 dl_ringyr1=1200 / dl_ringsp1=2 / dl_ring1=3
  T2 越级吸收拒绝：第1环塞 50000 年 → 拒绝、魂环原样退回（item 带 dl_year=50000）
  T3 第4环塞 88000 年（≤99999）→ 允许
  T4 第4环塞 120000 年（>99999）→ 拒绝
  T5 第7环塞 150000 年（第7环起不限）→ 允许
  T6 击杀魂兽掉落：魂环物品带 dl_year / dl_sp 且 dl_sp=1(曼陀罗蛇)、年份落在 300..2500
  T7 魂环年份 → 魂技伤害：dl_caster 玩家 10 点 magic 伤害，无环 17.5 伤害；1 环(1200年) 18.93 伤害
  T8 魂环属性 → 命中特效：人面魔蛛魂环(毒) 命中魂兽附加中毒
  T9 泰坦巨猿 Boss 战场仍正常生成（回归）
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v27.log"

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


def score(tag, target, obj):
    say(tag)
    send(f"scoreboard players get {target} {obj}", 0.25)


def count(tag, selector, dim="douluo:boss_arena", wait=0.45):
    say(tag)
    send("scoreboard players set #c dl_probe -1", 0.08)
    send(f"execute in {dim} store result score #c dl_probe if entity {selector}", 0.12)
    send("scoreboard players get #c dl_probe", wait)


def get(tag, target, path, dim="douluo:boss_arena"):
    say(tag)
    send(f"execute in {dim} run data get entity {target} {path}", 0.3)


send("say @@V27_START", 0.3)
send("gamerule doMobSpawning false", 0.2)
send("gamerule doMobLoot true", 0.2)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.4)
send("scoreboard players set Bot dl_power 30", 0.1)
send("scoreboard players set Bot dl_awakened 1", 0.1)
send("scoreboard players set Bot dl_wuhun 6", 0.1)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.05)
    send(f"scoreboard players set Bot dl_ringyr{i} 0", 0.05)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.05)
send("scoreboard players set Bot dl_rings 0", 0.1)


def reset_rings(n=0):
    send(f"scoreboard players set Bot dl_rings {n}", 0.08)
    for i in range(1, 10):
        send(f"scoreboard players set Bot dl_ring{i} {(i if i <= n else 0)}", 0.03)
        send(f"scoreboard players set Bot dl_ringyr{i} {(i * 100 if i <= n else 0)}", 0.03)
        send(f"scoreboard players set Bot dl_ringsp{i} {i if i <= n else 0}", 0.03)


def summon_ring(cmd, year, sp, x=0.5):
    send("execute in douluo:boss_arena run kill @e[type=minecraft:snowball]", 0.1)
    send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.1)
    # 抛在 y=28（空中）：雪球投射物落到地面会立刻碎裂消失，probe 需保证右键时实体还在
    send(f'execute in douluo:boss_arena run summon minecraft:snowball {x} 28 1.5 '
         f'{{Item:{{id:"minecraft:snowball",Count:1b,tag:{{CustomModelData:{cmd},dl_year:{year},dl_sp:{sp}}}}}}}', 0.15)
    send("execute as Bot at @s run function douluo:gameplay/items/right_click", 0.5)


# ---------------- T1 正常吸收（千年·人面魔蛛 1200 年） ----------------
reset_rings(0)
summon_ring(2103, 1200, 2)
score("T1_RINGS", "Bot", "dl_rings")
score("T1_TIER", "Bot", "dl_ring1")
score("T1_YEAR", "Bot", "dl_ringyr1")
score("T1_SP", "Bot", "dl_ringsp1")
count("T1_SNOWBALL_LEFT", "@e[type=minecraft:snowball]")

# ---------------- T2 越级吸收拒绝（第1环 50000 年） ----------------
reset_rings(0)
summon_ring(2104, 50000, 2)
score("T2_RINGS", "Bot", "dl_rings")
score("T2_YEAR1", "Bot", "dl_ringyr1")
count("T2_RETURNED_ITEMS", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8]")
get("T2_RETURN_YEAR", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,limit=1]", "Item.tag.dl_year")
get("T2_RETURN_SP", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,limit=1]", "Item.tag.dl_sp")

# ---------------- T3 第4环 88000 年（≤99999）允许 ----------------
reset_rings(3)
send("scoreboard players set Bot dl_power 100", 0.1)  # 第4环需魂力 ≥40，否则 fix_illegal_rings 会按魂力砍环
summon_ring(2104, 88000, 17)
score("T3_RINGS", "Bot", "dl_rings")
score("T3_YEAR4", "Bot", "dl_ringyr4")
score("T3_SP4", "Bot", "dl_ringsp4")
score("T3_TIER4", "Bot", "dl_ring4")

# ---------------- T4 第4环 120000 年（>99999）拒绝 ----------------
reset_rings(3)
summon_ring(2105, 120000, 17)
score("T4_RINGS", "Bot", "dl_rings")
score("T4_YEAR4", "Bot", "dl_ringyr4")
count("T4_RETURNED_ITEMS", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8]")
get("T4_RETURN_YEAR", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,limit=1]", "Item.tag.dl_year")

# ---------------- T5 第7环 150000 年（第7环起不限）允许 ----------------
reset_rings(6)
summon_ring(2105, 150000, 17)
score("T5_RINGS", "Bot", "dl_rings")
score("T5_YEAR7", "Bot", "dl_ringyr7")
score("T5_SP7", "Bot", "dl_ringsp7")

# ---------------- T6 击杀魂兽掉落的魂环带年份/兽种 ----------------
reset_rings(0)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.15)
send("execute in douluo:boss_arena run kill @e[type=minecraft:experience_orb]", 0.15)
send("execute in douluo:boss_arena run tp Bot 0.5 26 24.5", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn mandala_snake", 0.8)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.15)
send("execute in douluo:boss_arena run kill @e[type=minecraft:experience_orb]", 0.15)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 9999 minecraft:out_of_world", 1.2)
count("T6_RING_ITEMS", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,nbt={Item:{id:\"minecraft:snowball\"}}]")
get("T6_RING_YEAR", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,nbt={Item:{id:\"minecraft:snowball\"}},limit=1]", "Item.tag.dl_year")
get("T6_RING_SP", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,nbt={Item:{id:\"minecraft:snowball\"}},limit=1]", "Item.tag.dl_sp")
get("T6_RING_NAME", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8,nbt={Item:{id:\"minecraft:snowball\"}},limit=1]", "Item.tag.display.Name")
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.3)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.3)
send("scoreboard players set Bot dl_power 30", 0.1)

# ---------------- T7 魂环年份 → 魂技伤害 ----------------
reset_rings(0)
send("tag Bot add dl_caster", 0.1)
send("execute in douluo:boss_arena run summon minecraft:iron_golem 0.5 26 2.5 {NoAI:1b,NoGravity:1b,PersistenceRequired:1b}", 0.4)
send("execute in douluo:boss_arena run damage @e[type=minecraft:iron_golem,limit=1,sort=nearest] 10 minecraft:magic by Bot", 0.3)
get("T7_NO_RING_HP", "@e[type=minecraft:iron_golem,limit=1,sort=nearest]", "Health")
send("execute in douluo:boss_arena run kill @e[type=minecraft:iron_golem]", 0.2)
send("execute in douluo:boss_arena run summon minecraft:iron_golem 0.5 26 2.5 {NoAI:1b,NoGravity:1b,PersistenceRequired:1b}", 0.4)
reset_rings(1)
send("scoreboard players set Bot dl_ring1 3", 0.05)
send("scoreboard players set Bot dl_ringyr1 1200", 0.05)
send("scoreboard players set Bot dl_ringsp1 2", 0.05)
send("execute in douluo:boss_arena run damage @e[type=minecraft:iron_golem,limit=1,sort=nearest] 10 minecraft:magic by Bot", 0.3)
get("T7_RING_HP", "@e[type=minecraft:iron_golem,limit=1,sort=nearest]", "Health")
send("tag Bot remove dl_caster", 0.1)
send("execute in douluo:boss_arena run kill @e[type=minecraft:iron_golem]", 0.2)

# ---------------- T8 魂环属性（毒）命中附加中毒 ----------------
reset_rings(1)
send("scoreboard players set Bot dl_ring1 3", 0.05)
send("scoreboard players set Bot dl_ringyr1 3000", 0.05)
send("scoreboard players set Bot dl_ringsp1 2", 0.05)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn man_face_spider", 0.8)
get("T8_HP_BEFORE", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
send("tag Bot add dl_caster", 0.1)
send("execute in douluo:boss_arena run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 0.5 minecraft:magic by Bot", 0.4)
get("T8_HP_AFTER_HIT", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
get("T8_FX", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "ActiveEffects")
time.sleep(2.4)  # 蛛类载体免疫原版中毒 → 应靠自定义毒伤在 2.4 秒内掉 ~2 跳（每跳 ~0.89）
get("T8_HP_AFTER_POISON", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "Health")
send("tag Bot remove dl_caster", 0.1)
send("execute in douluo:boss_arena run kill @e[tag=dl_soulbeast]", 0.2)

# ---------------- T9 回归：Boss 战场仍能生成 ----------------
reset_rings(0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.3)
send("execute in douluo:boss_arena run effect give Bot minecraft:instant_health 1 20", 0.2)
send("execute in douluo:boss_arena run effect give Bot minecraft:resistance 120 3 true", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 10.5", 0.3)
send("execute as Bot at @s run function douluo:gameplay/boss/arena_enter_titan_ape", 0.5)
time.sleep(6.0)
count("T9_BOSS", "@e[tag=dl_boss]")
get("T9_BOSS_HP", "@e[tag=dl_boss,limit=1,sort=nearest]", "Health")
count("T9_FX", "@e[tag=dl_boss_fx]")

send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

text = "\n".join(lines)
print("\n===== MARKED LINES =====")
want = ("@@MARK", "has the following entity data", "has -?\\d+ \\[dl_probe\\]", "ActiveEffects", "dl_year", "dl_sp")
for l in lines:
    if any(k in l for k in ("@@MARK",)) or "has the following entity data" in l or "[dl_probe]" in l \
            or "Failed to execute" in l or "Unknown or incomplete" in l \
            or "Failed to load function" in l or "Couldn't parse" in l or "Exception" in l \
            or "Mixin" in l and ("error" in l.lower() or "Error" in l):
        print(l[:400])

print("\n===== KEY CHECKS =====")
print("startup mixin errors:", len(re.findall(r"Mixin apply error|InvalidMixinException|MixinTransformerError", text)))
print("datapack load errors:", len(re.findall(r"Failed to load function|Couldn't parse", text)))
print("command failures:", len(re.findall(r"Unknown or incomplete command|Invalid command", text)))
print("exceptions in log:", len(re.findall(r"Exception", text)))