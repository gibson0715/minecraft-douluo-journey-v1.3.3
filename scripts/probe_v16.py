# -*- coding: utf-8 -*-
"""v16 无头测试服探针：
1) 和平难度被自动恢复普通（模组 + 数据包双保险）
2) Boss 战场巨兽载体改为 magma_cube Size:40（约 20.8 格碰撞箱）、去除 NoAI、模型不再自转
3) 普通 Boss 保留原生 AI、模型也不再自转
4) 中心湖巨兽去重：重复实体只保留最近一份，CMD 统一 4001/4002
"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v16.log"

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
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

probes = [
    # ---- 1. 难度兜底 ----
    ("difficulty", 1.0),
    ("difficulty peaceful", 2.5),
    ("difficulty", 2.0),
    ("scoreboard objectives add dl_dbg dummy", 0.3),
    # ---- 2. 泰坦巨猿 Boss 战场 ----
    ("scoreboard players set #arena dl_arena_boss 1", 0.3),
    ("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 2.2),
    ("execute in douluo:boss_arena if entity @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape] run say TITAN_MAGMACUBE_OK", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape,limit=1] Size", 0.6),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape,limit=1] Health", 0.4),
    ("execute in douluo:boss_arena run attribute @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape,limit=1] minecraft:generic.max_health get", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape,limit=1] NoAI", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape,limit=1] Rotation", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_titan_ape,limit=1] item.tag.CustomModelData", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_titan_ape,limit=1] Rotation", 0.4),
    ("wait_spin_1", 1.8),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_titan_ape,limit=1] Rotation", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_titan_ape,limit=1] Rotation", 0.4),
    ("function douluo:gameplay/boss/arena_reset", 0.6),
    # ---- 3. 天青牛蟒 + 普通 Boss（比比东 Ravager）----
    ("scoreboard players set #arena dl_arena_boss 2", 0.3),
    ("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 1.0),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_azure_bull_python,limit=1] Size", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:magma_cube,tag=dl_boss_azure_bull_python,limit=1] Health", 0.4),
    ("function douluo:gameplay/boss/arena_reset", 0.5),
    ("scoreboard players set #arena dl_arena_boss 13", 0.3),
    ("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 1.0),
    ("execute in douluo:boss_arena if entity @e[type=minecraft:ravager,tag=dl_boss_bi_dong] run say BIDONG_RAVAGER_OK", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,tag=dl_boss_bi_dong,limit=1] NoAI", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_bi_dong,limit=1] Rotation", 0.4),
    ("wait_spin_2", 1.6),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_bi_dong,limit=1] Rotation", 0.4),
    ("function douluo:gameplay/boss/arena_reset", 0.6),
    # ---- 4. 中心湖重复模型去重 ----
    ("execute in minecraft:overworld run forceload add 1976 414 1992 450", 1.2),
    ("execute in minecraft:overworld run summon minecraft:marker 1984 75 422 {Tags:[\"dl_story_npc\",\"dl_story_titan_ape\",\"dl_v15\"]}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:marker 1984 75 423 {Tags:[\"dl_story_npc\",\"dl_story_titan_ape\",\"dl_v15\"]}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:marker 1984 75 421 {Tags:[\"dl_story_npc\",\"dl_story_titan_ape\",\"dl_v15\"]}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:item_display 1984 83.53 422 {Tags:[\"dl_story_model\",\"dl_story_model_titan_ape\",\"dl_v15\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:7020}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[17.5f,17.5f,17.5f]},view_range:128.0f}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:item_display 1984 83.53 423 {Tags:[\"dl_story_model\",\"dl_story_model_titan_ape\",\"dl_v15\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:7020}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[17.5f,17.5f,17.5f]},view_range:128.0f}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:item_display 1984 83.53 421 {Tags:[\"dl_story_model\",\"dl_story_model_titan_ape\",\"dl_v15\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:7020}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[17.5f,17.5f,17.5f]},view_range:128.0f}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:text_display 1984 96.9 422 {Tags:[\"dl_story_name\",\"dl_story_name_titan_ape\",\"dl_v15\"],}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:text_display 1984 96.9 423 {Tags:[\"dl_story_name\",\"dl_story_name_titan_ape\",\"dl_v15\"],}", 0.3),
    ("execute in minecraft:overworld run summon minecraft:text_display 1984 96.9 421 {Tags:[\"dl_story_name\",\"dl_story_name_titan_ape\",\"dl_v15\"],}", 0.3),
    ("execute in minecraft:overworld run function douluo:gameplay/story/ensure_titan_ape", 0.8),
    ("execute in minecraft:overworld store result score #cnt dl_dbg if entity @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=dl_v15]", 0.3),
    ("scoreboard players get #cnt dl_dbg", 0.3),
    ("execute in minecraft:overworld store result score #cnt dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,tag=dl_v15]", 0.3),
    ("scoreboard players get #cnt dl_dbg", 0.3),
    ("execute in minecraft:overworld store result score #cnt dl_dbg if entity @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=dl_v15]", 0.3),
    ("scoreboard players get #cnt dl_dbg", 0.3),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,tag=dl_v15,limit=1] item.tag.CustomModelData", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,tag=dl_v15,limit=1] Pos", 0.4),
    # 再跑一次 ensure 验证幂等（不会新增）
    ("execute in minecraft:overworld run function douluo:gameplay/story/ensure_titan_ape", 0.6),
    ("execute in minecraft:overworld store result score #cnt dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,tag=dl_v15]", 0.3),
    ("scoreboard players get #cnt dl_dbg", 0.3),
    # 清理中心湖测试实体与 forceload
    ("execute in minecraft:overworld run kill @e[tag=dl_story_titan_ape]", 0.3),
    ("execute in minecraft:overworld run kill @e[tag=dl_story_model_titan_ape]", 0.3),
    ("execute in minecraft:overworld run kill @e[tag=dl_story_name_titan_ape]", 0.3),
    ("execute in minecraft:overworld run forceload remove 1976 414 1992 450", 0.4),
    # ---- 5. reload 无报错 ----
    ("reload", 4.0),
    ("difficulty", 0.5),
    ("stop", 1.0),
]
for cmd, w in probes:
    if cmd.startswith("wait_"):
        time.sleep(w); continue
    send(cmd, w)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["_OK", "has the following entity data", "No entity data", "score is", "The difficulty is", "has been updated",
        "ERROR", "Exception", "Mixin", "Failed", "Done (", "Unknown", "Parsing error", "Could not", "Loaded", "v16"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:900])