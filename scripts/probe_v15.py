# -*- coding: utf-8 -*-
"""v15 无头测试服探针：验证数据包加载、魂兽载体、21 格巨兽与残模型清理、Boss 战场防瞬赢门槛。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v15.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 150 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")

def send(cmd, wait=0.8):
    print(">>>", cmd)
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

probes = [
    # ---- 魂兽载体（4 种代表宿主）----
    ("execute positioned 0 80 0 run douluo_beast spawn mandala_snake", 0.8),
    ("execute positioned 2 80 0 run douluo_beast spawn man_face_spider", 0.8),
    ("execute positioned 4 80 0 run douluo_beast spawn phoenix_tail_snake", 0.8),
    ("execute positioned 6 80 0 run douluo_beast spawn amethyst_wing_lion", 0.8),
    ("execute positioned 8 80 0 run douluo_beast spawn ghost_wolf", 0.3),
    ("execute positioned 10 80 0 run douluo_beast spawn earth_bear", 0.3),
    ("execute positioned 12 80 0 run douluo_beast spawn ice_snow_fox", 0.3),
    ("execute positioned 14 80 0 run douluo_beast spawn gale_wolf", 0.3),
    ("execute positioned 16 80 0 run douluo_beast spawn icefield_scorpion", 0.3),
    ("execute positioned 18 80 0 run douluo_beast spawn purple_thunder_eagle", 0.3),
    ("execute positioned 20 80 0 run douluo_beast spawn dark_gold_bear", 0.3),
    ("execute positioned 22 80 0 run douluo_beast spawn crypt_spider_empress", 0.3),
    ("execute positioned 24 80 0 run douluo_beast spawn polar_snow_ape", 0.3),
    ("execute positioned 26 80 0 run douluo_beast spawn soul_eater_flower", 0.3),
    ("execute positioned 28 80 0 run douluo_beast spawn golden_crocodile_king", 0.3),
    ("execute positioned 30 80 0 run douluo_beast spawn xuanbing_snake_emperor", 0.3),
    ("execute if entity @e[tag=dl_soulbeast] run say BEAST_COUNT_OK", 0.3),
    ("data get entity @e[tag=dl_soulbeast_model,limit=1] tag", 0.3),
    ("execute if entity @e[tag=dl_soulbeast,type=minecraft:zoglin] run say ZOGLIN_CARRIER_OK", 0.4),
    ("execute if entity @e[tag=dl_soulbeast,type=minecraft:spider] run say SPIDER_CARRIER_OK", 0.4),
    ("execute if entity @e[tag=dl_soulbeast,type=minecraft:husk] run say HUSK_CARRIER_OK", 0.4),
    ("execute if entity @e[tag=dl_soulbeast,type=minecraft:ravager] run say RAVAGER_CARRIER_OK", 0.4),
    ("data get entity @e[tag=dl_soulbeast,limit=1] Health", 0.4),
    ("data get entity @e[tag=dl_soulbeast_model,limit=1] transformation.translation", 0.4),
    ("data get entity @e[tag=dl_soulbeast_model,limit=1] item.tag.CustomModelData", 0.4),
    ("douluo_beast clear", 0.6),
    ("execute unless entity @e[tag=dl_soulbeast] unless entity @e[tag=dl_soulbeast_model] run say BEAST_CLEAR_OK", 0.4),
    # ---- 中心湖 21 格巨兽 ----
    ("execute in minecraft:overworld run forceload add 1976 414 1992 450", 1.5),
    ("execute in minecraft:overworld run function douluo:gameplay/story/migrate_v14_giants", 0.8),
    ("execute in minecraft:overworld positioned 1984 76 442 run summon minecraft:item_display 1984 78 442 {Tags:[\"dl_sx_model\"],item:{id:\"minecraft:amethyst_shard\",Count:1b}}", 0.6),
    ("execute in minecraft:overworld positioned 1984 76 442 run summon minecraft:item_display 1984 78 442 {Tags:[\"dl_zhen_model\"],item:{id:\"minecraft:amethyst_shard\",Count:1b}}", 0.6),
    ("execute in minecraft:overworld run function douluo:gameplay/setup/world_story_npcs", 1.5),
    ("execute in minecraft:overworld run function douluo:gameplay/story/ensure_titan_ape", 1.0),
    ("execute in minecraft:overworld run function douluo:gameplay/story/ensure_azure_bull_python", 1.0),
    ("execute in minecraft:overworld unless entity @e[tag=dl_sx_model] unless entity @e[tag=dl_zhen_model] run say STALE_SIXWING_CLEARED", 0.4),
    ("execute in minecraft:overworld run data get entity @e[type=marker,tag=dl_story_titan_ape,tag=dl_v15,limit=1] Pos", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,tag=dl_v15,limit=1] transformation.scale", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_azure_bull_python,tag=dl_v15,limit=1] transformation.scale", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,tag=dl_v15,limit=1] Pos", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_azure_bull_python,tag=dl_v15,limit=1] Pos", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_name_azure_bull_python,tag=dl_v15,limit=1] Pos", 0.4),
    ("execute in minecraft:overworld if entity @e[tag=dl_story_model_azure_bull_python,tag=dl_v15] if entity @e[tag=dl_story_model_titan_ape,tag=dl_v15] run say BOTH_GIANTS_21_OK", 0.4),
    # ---- Boss 战场状态机防瞬赢 ----
    ("scoreboard players set #arena dl_arena_boss 2", 0.3),
    ("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 1.0),
    ("execute in douluo:boss_arena run data get entity @e[type=!minecraft:player,tag=dl_boss_azure_bull_python,limit=1] Pos", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=!minecraft:player,tag=dl_boss_azure_bull_python,limit=1] Health", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_azure_bull_python,limit=1] Pos", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_azure_bull_python,limit=1] transformation.scale", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_azure_bull_python,limit=1] item.tag.CustomModelData", 0.4),
    # 模拟“刚进战场尚未完成武装”：清掉所有 boss，留一个未 armed 的 anchor → check_victory 不应判胜
    ("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4),
    ("execute in douluo:boss_arena run summon minecraft:marker 0.5 26 14.5 {Tags:[\"dl_boss_anchor_azure_bull_python\"]}", 0.4),
    ("execute in douluo:boss_arena run function douluo:gameplay/boss/check_victory", 0.5),
    ("execute in douluo:boss_arena if entity @e[type=minecraft:marker,tag=dl_boss_anchor_azure_bull_python] run say UNARMED_NO_VICTORY_OK", 0.3),
    # 打上 armed 标签且无 Boss：check_victory 正常判定胜利并清理 anchor
    ("execute in douluo:boss_arena run tag @e[type=minecraft:marker,tag=dl_boss_anchor_azure_bull_python] add dl_boss_armed_azure_bull_python", 0.3),
    ("execute in douluo:boss_arena run function douluo:gameplay/boss/check_victory", 0.6),
    ("execute in douluo:boss_arena unless entity @e[type=minecraft:marker,tag=dl_boss_anchor_azure_bull_python] run say ARMED_VICTORY_OK", 0.3),
    # 清理测试残留
    ("function douluo:gameplay/boss/arena_reset", 0.5),
    ("execute in minecraft:overworld run forceload remove 1976 414 1992 450", 0.5),
    ("reload", 4.0),
    ("stop", 1.0),
]
for cmd, w in probes:
    send(cmd, w)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["_OK", "CLEARED", "has the following entity data", "No entity", "ERROR", "Exception",
        "Mixin", "Failed", "Done (", "Unknown", "data get", "modified", "Parsing error", "Could not"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:800])