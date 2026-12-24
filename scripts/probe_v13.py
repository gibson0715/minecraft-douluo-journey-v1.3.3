# -*- coding: utf-8 -*-
"""v13 运行时探针：新维度、Boss 战场、剧情 NPC、魂兽命令、杀戮之都竞技场。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v13.log"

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


t = threading.Thread(target=reader, daemon=True)
t.start()

start = time.time()
while time.time() - start < 120 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")


def send(cmd, wait=0.8):
    print(">>>", cmd)
    try:
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
    except Exception as e:
        print("send failed", e)
    time.sleep(wait)


probes = [
    # 维度与 Boss 战场
    ("execute in douluo:boss_arena run forceload add -8 -8 8 8", 1.5),
    ("execute in douluo:boss_arena run setblock 0 26 0 minecraft:stone", 0.6),
    ("execute in douluo:boss_arena positioned 0.5 26 4.5 run function douluo:gameplay/boss/spawn_bi_dong", 1.0),
    ("execute in douluo:boss_arena if entity @e[tag=dl_boss_bi_dong] run say ARENA_BOSS_OK", 0.5),
    ("execute in douluo:boss_arena if entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong] run say ARENA_MODEL_OK", 0.5),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] Health", 0.5),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] CustomName", 0.5),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong,limit=1] item", 0.5),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong,limit=1] Pos", 0.5),
    ("execute in douluo:boss_arena run function douluo:gameplay/boss/arena_leave_bi_dong", 0.6),
    ("scoreboard players get #arena dl_arena_busy", 0.5),
    ("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.5),
    # 剧情 NPC：加载区块后用 ensure 函数（与 world_story_npcs 同一批指令）
    ("forceload add 3580 888 3590 900", 1.0),
    ("function douluo:gameplay/story/ensure_bi_dong", 1.5),
    ("function douluo:gameplay/story/ensure_bi_dong", 0.8),
    ("execute in minecraft:overworld if entity @e[type=minecraft:marker,tag=dl_story_bi_dong] run say NPC_MARKER_OK", 0.5),
    ("execute in minecraft:overworld if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong] run say NPC_MODEL_OK", 0.5),
    ("execute in minecraft:overworld if entity @e[type=minecraft:text_display,tag=dl_story_name_bi_dong] run say NPC_TEXT_OK", 0.5),
    ("execute in minecraft:overworld run data get entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong,limit=1] item", 0.5),
    ("execute in minecraft:overworld run data get entity @e[type=minecraft:text_display,tag=dl_story_name_bi_dong,limit=1] text", 0.5),
    ("execute in minecraft:overworld run function douluo:gameplay/story/ensure_tang_san", 0.5),
    ("execute in minecraft:overworld run function douluo:gameplay/story/talk_bi_dong", 0.5),
    # 魂兽命令（服务端模组）
    ("douluo_beast list", 0.8),
    ("douluo_beast spawn ghost_wolf", 1.0),
    ("execute if entity @e[tag=dl_soulbeast] run say BEAST_OK", 0.5),
    ("execute if entity @e[tag=dl_soulbeast_model] run say BEAST_MODEL_OK", 0.5),
    ("data get entity @e[tag=dl_soulbeast,limit=1] DeathLootTable", 0.5),
    ("data get entity @e[tag=dl_soulbeast,limit=1] Passengers", 1.0),
    ("douluo_beast spawn dark_gold_bear", 1.0),
    ("execute if entity @e[tag=dl_beast_key_dark_gold_bear] run say BEAST_BEAR_OK", 0.5),
    ("douluo_beast spawn bi_dong_boss", 0.6),
    ("douluo_beast clear", 0.8),
    ("execute unless entity @e[tag=dl_soulbeast] run say BEAST_CLEAR_OK", 0.5),
    # 杀戮之都竞技场
    ("execute in douluo:slaughter_city run forceload add -8 -8 8 48", 1.5),
    ("execute in douluo:slaughter_city positioned 0.5 40 4.5 run function douluo:gameplay/shalu/spawn_t1", 1.0),
    ("execute in douluo:slaughter_city if entity @e[tag=dl_shalu_opp_t1] run say SHALU_T1_OK", 0.5),
    ("execute in douluo:slaughter_city positioned 0.5 40 4.5 run function douluo:gameplay/shalu/spawn_t2", 1.0),
    ("execute in douluo:slaughter_city if entity @e[tag=dl_shalu_opp_t2] run say SHALU_T2_OK", 0.5),
    ("execute in douluo:slaughter_city run function douluo:gameplay/shalu/help", 0.5),
    ("execute in douluo:slaughter_city run function douluo:gameplay/shalu/tp_arena", 0.5),
    ("execute in douluo:slaughter_city run function douluo:gameplay/shalu/tp_market", 0.5),
    ("execute in douluo:slaughter_city run function douluo:gameplay/shalu/tp_plaza", 0.5),
    # 重新加载数据包，确认函数与 loot 无语法错误
    ("reload", 4.0),
    ("stop", 1.0),
]

for cmd, w in probes:
    try:
        send(cmd, w)
    except Exception as e:
        print("send failed", cmd, e)
        break
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
t.join(timeout=5)
print("exit", p.returncode)

bad_keys = ["ERROR", "Exception", "Failed", "Couldn't", "Could not", "Unknown or incomplete", "parse", "Mixin apply", "Invalid", "No such"]
print("\n===== interesting log lines =====")
for i, l in enumerate(lines):
    if any(k in l for k in bad_keys) or any(tag in l for tag in ["_OK", "Health", "Pos", "item", "CustomName", "text", "DeathLootTable", "Passengers", "dl_arena_busy", "Done ("]):
        print(l)