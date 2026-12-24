# -*- coding: utf-8 -*-
"""v18B 探针：验证 1.8.0 + v18 数据包在专用服上：
1) 数据包无加载/解析报错；
2) spawn_bi_dong 生成的 Boss 模型是 CMD 4016（新专属战斗模型 boss_bi_dong），不再是 4005 紫袍教皇；
3) busy=0 时 second_tick 的残渣清扫 + Java sweepOrphans 能清掉 arena 里的残留 dl_boss / dl_boss_model / dl_boss_fx；
4) 清掉 probe 阶段遗留的 3 个 armor_stand。
"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v18b.log"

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
while time.time() - start < 200 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s", flush=True)


def send(cmd, wait=0.5):
    print(">>>", cmd, flush=True)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("gamerule doMobSpawning false", 0.2)
# 清旧 probe 残留
send("execute in douluo:boss_arena run kill @e[type=minecraft:armor_stand,tag=dl_t_a]", 0.4)
send("execute in douluo:boss_arena run kill @e[type=minecraft:armor_stand,tag=dl_t_b]", 0.4)
send("execute in douluo:boss_arena run kill @e[type=minecraft:armor_stand,tag=dl_t_c]", 0.4)
# 1) 召唤比比东 Boss（应使用 4016 新模型）
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run function douluo:gameplay/boss/spawn_bi_dong", 0.5)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong,limit=1] item.tag.CustomModelData", 0.5)
send("execute in douluo:boss_arena run data get entity @e[type=minecraft:ravager,tag=dl_boss_bi_dong,limit=1] Health", 0.5)
# 2) 造“残留”：仿照正式存档里的孤儿实体（模型 display / 残余 bfx / 野生 Boss 载体）
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run summon minecraft:item_display ~ ~ ~ {Tags:[\"dl_boss_fx\",\"dl_orphan_probe\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:5724}}}", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run summon minecraft:item_display ~ ~ ~ {Tags:[\"dl_mod_fx\",\"dl_orphan_probe\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:5751}}}", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run summon minecraft:item_display ~ ~ ~ {Tags:[\"dl_boss_model\",\"dl_boss_model_orion_probe\",\"dl_orphan_probe\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:4005}}}", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run summon minecraft:magma_cube ~ ~ ~ {Tags:[\"dl_boss\",\"dl_boss_orion_probe\",\"dl_orphan_probe\"],Size:4}", 0.4)
send("execute in douluo:boss_arena run data get entity @e[tag=dl_orphan_probe,limit=1] UUID", 0.3)
print("--- before sweep: count orphan probe ---", flush=True)
send("execute in douluo:boss_arena run execute if entity @e[tag=dl_orphan_probe] run say orphan_exists_before", 0.3)
# 等 4 秒（second_tick 每秒一次 + Java sweepOrphans 每 20 tick 一次 + arena_tick）
time.sleep(4.5)
print("--- after sweep ---", flush=True)
send("execute in douluo:boss_arena run execute if entity @e[tag=dl_orphan_probe] run say orphan_exists_after", 0.4)
send("execute in douluo:boss_arena positioned 0.5 26 0.5 run execute if entity @e[tag=dl_orphan_probe] run say orphan_near_spawn_after", 0.4)
send("execute in douluo:boss_arena run kill @e[tag=dl_orphan_probe]", 0.3)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss]", 0.3)
send("execute in douluo:boss_arena run kill @e[type=minecraft:item_display]", 0.3)
send("execute in douluo:boss_arena run kill @e[type=minecraft:marker]", 0.3)
send("stop", 1.0)
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
print("exit", p.returncode)

print("\n===== interesting log lines =====")
keys = ["orphan", "CustomModelData", "has the following", "Couldn't load", "Failed to load", "Parsing error",
        "ERROR", "Exception", "douluo-ui", "Done (", "Killed", "No entity was found", "Summoned new"]
for l in lines:
    if any(k in l for k in keys):
        print(l[:300])