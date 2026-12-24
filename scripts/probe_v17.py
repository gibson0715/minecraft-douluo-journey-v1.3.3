# -*- coding: utf-8 -*-
"""v17 无头测试服探针：
1) v17 数据包 load 正常：剧情 NPC 去重函数执行后 forceload 清空、无命令报错；
2) 武魂城剧情 NPC 去重：模拟 3 份重叠的 dl_story_model_bi_dong（CMD 7001），执行 dedupe_v17_apply 后只剩 1 份且 CMD=7001；
3) BossSkillManager 生效：Boss 战场生成比比东 + dl_target_dummy 假人，观测
   - DEBUG 日志出现 [dl-boss] bi_dong begin/finish 技能分段；
   - 场上出现 dl_boss_fx 特效实体；
   - Boss 模型 Pos / Rotation 被动作关键帧驱动变化；
   - 假人掉血（技能命中判定生效）。
"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v17.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-Ddouluo.boss.debug=true", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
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
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.6):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


# ---- 0. 基础准备 ----
send("scoreboard objectives add dl_dbg dummy", 0.3)
send("gamerule doMobSpawning false", 0.3)
send("difficulty normal", 0.4)

# ---- 1. load 完成后的 forceload 清理检查 ----
time.sleep(1.5)
send("forceload query", 0.8)

# ---- 2. 武魂城 3 份重叠紫色教皇模型去重 ----
send("forceload add 3584 893", 1.5)
MODEL = ('{Tags:["dl_story_model","dl_story_model_bi_dong","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,'
         'tag:{CustomModelData:7001}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],'
         'right_rotation:[0f,0f,0f,1f],scale:[0.98f,0.98f,0.98f]},view_range:32.0f}')
for dx, dz in ((0, 0), (0, 0.4), (0.4, 0)):
    send(f"execute in minecraft:overworld run summon minecraft:item_display {3584 + dx} 101.49 {893 + dz} {MODEL}", 0.25)
for dx in (0, 0.3):
    send(f'execute in minecraft:overworld run summon minecraft:marker {3584 + dx} 101 893 {{Tags:["dl_story_npc","dl_story_bi_dong","dl_v15"]}}', 0.25)
send('execute in minecraft:overworld run summon minecraft:text_display 3584 102.83 893 {Tags:["dl_story_name","dl_story_name_bi_dong","dl_v15"],text:"bi_dong"}', 0.25)
send("execute in minecraft:overworld store result score #before dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong]", 0.3)
send("scoreboard players get #before dl_dbg", 0.3)
send("function douluo:gameplay/story/dedupe_v17_apply", 1.0)
send("execute in minecraft:overworld store result score #m dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong]", 0.3)
send("scoreboard players get #m dl_dbg", 0.3)
send("execute in minecraft:overworld store result score #k dl_dbg if entity @e[type=minecraft:marker,tag=dl_story_bi_dong]", 0.3)
send("scoreboard players get #k dl_dbg", 0.3)
send("execute in minecraft:overworld store result score #n dl_dbg if entity @e[type=minecraft:text_display,tag=dl_story_name_bi_dong]", 0.3)
send("scoreboard players get #n dl_dbg", 0.3)
send("execute in minecraft:overworld run data get entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong,limit=1] item.tag.CustomModelData", 0.4)
send("execute in minecraft:overworld run kill @e[tag=dl_story_bi_dong]", 0.3)
send("execute in minecraft:overworld run kill @e[tag=dl_story_model_bi_dong]", 0.3)
send("execute in minecraft:overworld run kill @e[tag=dl_story_name_bi_dong]", 0.3)
send("forceload remove 3584 893", 0.3)

# ---- 3. Boss 战场：比比东 + 假人 ----
send("kill @e[type=minecraft:husk,tag=dl_target_dummy]", 0.3)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 9.5 run summon minecraft:husk ~ ~ ~ {Tags:[\"dl_target_dummy\"],NoAI:1b,Silent:1b,PersistenceRequired:1b,Attributes:[{Name:\"minecraft:generic.max_health\",Base:100000.0d},{Name:\"minecraft:generic.knockback_resistance\",Base:1.0d}],Health:100000.0f}", 0.4)
send("scoreboard players set #arena dl_arena_boss 13", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 1.0)
send("execute in douluo:boss_arena if entity @e[type=minecraft:ravager,tag=dl_boss_bi_dong] run say BIDONG_SPAWNED_OK", 0.3)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,tag=dl_boss_bi_dong,limit=1] Health", 0.3)
# 观测 12 秒：模型坐标/特效数/假人血量
for i in range(12):
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_bi_dong,limit=1] Pos", 0.25)
    send("execute in douluo:boss_arena store result score #fx dl_dbg if entity @e[tag=dl_boss_fx]", 0.25)
    send("scoreboard players get #fx dl_dbg", 0.25)
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_target_dummy,limit=1] Health", 0.25)
    time.sleep(0.4)
# 第二条：泰坦巨猿（巨兽，size 5.0）在竞技场中尺寸放大验证
send("function douluo:gameplay/boss/arena_reset", 0.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_target_dummy]", 0.3)
send("execute in douluo:boss_arena positioned 0.5 26 6.5 run summon minecraft:husk ~ ~ ~ {Tags:[\"dl_target_dummy\"],NoAI:1b,Silent:1b,PersistenceRequired:1b,Attributes:[{Name:\"minecraft:generic.max_health\",Base:100000.0d},{Name:\"minecraft:generic.knockback_resistance\",Base:1.0d}],Health:100000.0f}", 0.3)
send("scoreboard players set #arena dl_arena_boss 1", 0.2)
send("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/arena_spawn_dispatch", 1.0)
for i in range(8):
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_model_titan_ape,limit=1] Pos", 0.25)
    send("execute in douluo:boss_arena store result score #fx dl_dbg if entity @e[tag=dl_boss_fx]", 0.25)
    send("scoreboard players get #fx dl_dbg", 0.25)
    send("execute in douluo:boss_arena run data get entity @e[tag=dl_target_dummy,limit=1] Health", 0.25)
    time.sleep(0.4)
# 清理 + reload 检查
send("function douluo:gameplay/boss/arena_reset", 0.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_target_dummy]", 0.3)
send("kill @e[type=minecraft:husk,tag=dl_target_dummy]", 0.3)
send("reload", 4.0)
send("forceload query", 1.0)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["_OK", "has the following entity data", "score is", "The difficulty is", "ERROR", "Exception", "Failed",
        "Unknown", "Parsing error", "Could not", "[dl-boss]", "Marked chunk", "Unmarked", "v17", "Saved the game", "force"]
shown = 0
for l in lines:
    if any(k in l for k in keys):
        print(l[:900])
        shown += 1
        if shown > 180:
            print("... (truncated)")
            break