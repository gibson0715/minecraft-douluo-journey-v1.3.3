# -*- coding: utf-8 -*-
"""v26 探针（服务端，Carpet 假人 Bot/Bot2）：
  T1 玩法说明 / 作弊指令大全各页函数可正常执行（无命令报错）
  T2 中立魂兽（曼陀罗蛇）在 Bot 面前 10 秒不主动攻击；战利品表 = douluo:entities/beast_mandala_snake
  T3 天生敌对魂兽（人面魔蛛）会主动攻击 Bot
  T4 中立魂兽（幽冥狼）被 Bot 打一下后激怒反击
  T5 击杀魂兽 → 掉落十年魂环(2101) + 替代原版掉落物 + 经验球
  T6 主世界原版生物清理：僵尸被清、村民保留
  T7 泰坦巨猿 Boss 战场：Boss 生成、动作期间载体跟着模型位移、Boss 特效 display 存在、reward_titan_ape 发十万年魂环(2105)
只看服务端可见的客观结果；顶部 Boss 血条/伤害数字是纯客户端渲染，需进游戏确认。
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v26.log"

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


def count(tag, selector, dim="douluo:boss_arena", wait=0.55):
    send(f"say @@CNT {tag}", 0.08)
    send("scoreboard players set #c dl_probe -1", 0.08)
    send(f"execute in {dim} store result score #c dl_probe if entity {selector}", 0.12)
    send("scoreboard players get #c dl_probe", wait)


def get(tag, target, path, dim="douluo:boss_arena", extra=""):
    send(f"say @@GET {tag}", 0.08)
    send(f"execute in {dim} run data get entity {target}{extra} {path}", 0.3)


send("say @@V26_START", 0.3)
send("gamerule doMobSpawning false", 0.2)
send("gamerule doMobLoot true", 0.2)
send("scoreboard objectives add dl_probe dummy", 0.2)
send("player Bot kill", 0.2)
send("player Bot2 kill", 0.2)
send("execute in douluo:boss_arena run forceload add -64 -96 64 64", 3.0)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run player Bot spawn", 1.5)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.4)

# ---------------- T1 ----------------
send("say @@T1_BEGIN")
for fn in ["help", "help_cheats", "help_cheats/basic", "help_cheats/boss1", "help_cheats/boss2", "help_cheats/items",
           "help_cheats/level", "help_cheats/npc", "help_cheats/shalu", "help_cheats/skills", "help_cheats/tp"]:
    send(f"execute as Bot run function douluo:gameplay/{fn}", 0.15)
send("say @@T1_END", 0.4)

# ---------------- T2 ----------------
send("say @@T2_BEGIN")
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn mandala_snake", 0.6)
get("T2_LOOT_TABLE", "@e[tag=dl_soulbeast,limit=1,sort=nearest]", "DeathLootTable")
get("T2_BOT_HP_0S", "Bot", "Health")
time.sleep(5.0)
get("T2_BOT_HP_5S", "Bot", "Health")
time.sleep(5.0)
get("T2_BOT_HP_10S", "Bot", "Health")
count("T2_BEAST", "@e[tag=dl_soulbeast]")
send("say @@T2_END")

# ---------------- T3 ----------------
send("say @@T3_BEGIN")
send("execute in douluo:boss_arena run kill @e[tag=dl_soulbeast]", 0.3)
send("execute in douluo:boss_arena run effect give Bot minecraft:resistance 60 4 true", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn dark_gold_bear", 0.6)
time.sleep(7.0)
get("T3_BOT_HP_7S", "Bot", "Health")
send("say @@T3_END")

# ---------------- T4 ----------------
send("say @@T4_BEGIN")
send("execute in douluo:boss_arena run kill @e[tag=dl_soulbeast]", 0.3)
send("execute in douluo:boss_arena run effect clear Bot", 0.15)
send("execute in douluo:boss_arena run effect give Bot minecraft:instant_health 1 20", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 4.5", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn ghost_wolf", 0.6)
time.sleep(3.5)
get("T4_BOT_HP_BEFORE_HIT", "Bot", "Health")
send("execute in douluo:boss_arena run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 1 minecraft:player_attack by Bot", 0.3)
time.sleep(8.0)
get("T4_BOT_HP_AFTER_HIT", "Bot", "Health")
send("say @@T4_END")

# ---------------- T5 ----------------
send("say @@T5_BEGIN")
send("execute in douluo:boss_arena run kill @e[tag=dl_soulbeast]", 0.3)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.15)
send("execute in douluo:boss_arena run kill @e[type=minecraft:experience_orb]", 0.15)
send("execute in douluo:boss_arena run effect give Bot minecraft:instant_health 1 20", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 24.5", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run douluo_beast spawn mandala_snake", 0.6)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item]", 0.15)
send("execute in douluo:boss_arena run kill @e[type=minecraft:experience_orb]", 0.15)
send("execute in douluo:boss_arena positioned 0.5 26 1.5 run damage @e[tag=dl_soulbeast,limit=1,sort=nearest] 9999 minecraft:out_of_world", 1.2)
count("T5_ITEMS", "@e[type=minecraft:item,x=0,y=25,z=1,distance=..8]")
count("T5_RING_2101", "@e[type=minecraft:item,nbt={Item:{tag:{CustomModelData:2101}}},x=0,y=25,z=1,distance=..8]")
count("T5_XP_ORBS", "@e[type=minecraft:experience_orb,x=0,y=25,z=1,distance=..8]")
send("say @@T5_END")

# ---------------- T6 ----------------
send("say @@T6_BEGIN")
send("execute in minecraft:overworld run forceload add 0 0 15 15", 2.5)
send("execute in minecraft:overworld positioned 8.5 120 8.5 run player Bot2 spawn", 1.5)
send("gamemode survival Bot2", 0.2)
send("execute in minecraft:overworld run tp Bot2 8.5 120 8.5", 0.3)
send('execute in minecraft:overworld run summon minecraft:zombie 8.5 119.0 6.5 {Tags:["probe_z"],NoGravity:1b}', 0.3)
send('execute in minecraft:overworld run summon minecraft:villager 11.5 119.0 6.5 {NoGravity:1b}', 0.3)
time.sleep(3.2)
count("T6_ZOMBIE_LEFT", "@e[type=minecraft:zombie,tag=probe_z]", dim="minecraft:overworld")
count("T6_VILLAGER_LEFT", "@e[type=minecraft:villager,x=11,y=118,z=6,distance=..6]", dim="minecraft:overworld")
send("player Bot2 kill", 0.3)
send("say @@T6_END")

# ---------------- T7 ----------------
send("say @@T7_BEGIN")
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run effect give Bot minecraft:instant_health 1 20", 0.2)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run effect give Bot minecraft:resistance 120 3 true", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 26 10.5", 0.3)
send("execute as Bot at @s run function douluo:gameplay/boss/arena_enter_titan_ape", 0.5)
time.sleep(7.0)
count("T7_BOSS", "@e[tag=dl_boss]")
get("T7_BOSS_TYPE", "@e[tag=dl_boss,limit=1,sort=nearest]", "id")
get("T7_BOSS_HP", "@e[tag=dl_boss,limit=1,sort=nearest]", "Health")
get("T7_BOT_HP_PRE", "Bot", "Health")
count("T7_FX_0", "@e[tag=dl_boss_fx]")

samples = []
for i in range(14):
    send(f"say @@P {i}", 0.05)
    send("execute in douluo:boss_arena store result score #bx dl_probe run data get entity @e[tag=dl_boss,limit=1,sort=nearest] Pos[0] 100", 0.1)
    send("scoreboard players get #bx dl_probe", 0.1)
    send("execute in douluo:boss_arena store result score #bz dl_probe run data get entity @e[tag=dl_boss,limit=1,sort=nearest] Pos[2] 100", 0.1)
    send("scoreboard players get #bz dl_probe", 0.15)
    if i in (4, 9):
        count(f"T7_FX_{i}", "@e[tag=dl_boss_fx]")
get("T7_BOT_HP_POST", "Bot", "Health")
get("T7_MODEL", "@e[tag=dl_boss_model_titan_ape,limit=1,sort=nearest]", "Pos")

# 奖励：十万年魂环 2105
send("execute as Bot at @s run function douluo:gameplay/boss/reward_titan_ape", 0.6)
send("say @@T7_INV", 0.05)
send("data get entity Bot Inventory", 0.5)
send("say @@T7_END")

send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

# ---------------- 结果汇总 ----------------
text = "\n".join(lines)
print("\n===== SUMMARY =====")
mode = None
for l in lines:
    if l.startswith("[Server thread/INFO]: [") and "say" in l.lower():
        pass
    m = re.search(r"\[Server\] (?:\[.*?\] )?(.+)$", l)
    if "@@CNT " in l or "@@GET " in l or "@@P " in l or "@@T" in l or "Failed" in l or "Unknown" in l \
            or "error" in l.lower() and "Error" not in l[:5] or "Exception" in l or "has -?\d+ \[dl_probe\]" in l \
            or "has the following entity data" in l or "CustomModelData" in l or "DeathLootTable" in l:
        print(l[:420])

print("\n===== KEY CHECKS =====")
print("has 2101 ring drop:", "CustomModelData: 2101" in text)
print("has 2105 ring in inventory:", "CustomModelData: 2105" in text)
print("startup mixin errors:", len(re.findall(r"Mixin apply error|InvalidMixinException|MixinTransformerError", text)))
print("datapack load errors:", len(re.findall(r"Failed to load function|Couldn't parse", text)))
print("command failures:", len(re.findall(r"Unknown or incomplete command|Failed to execute|Invalid command", text)))
for pat in ["mixins", "MobEntityMixin"]:
    hits = [l for l in lines if pat in l and ("error" in l.lower() or "Error" in l)]
    print(pat, "error lines:", len(hits))