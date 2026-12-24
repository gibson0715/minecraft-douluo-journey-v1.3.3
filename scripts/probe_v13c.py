# -*- coding: utf-8 -*-
"""v13c 运行时探针：核实无限隐身效果是否写入 Boss/竞技场宿主，并在测试服自建竞技场地面避免旧测试世界缺地形。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v13c.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 120 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")

def send(cmd, wait=0.7):
    print(">>>", cmd)
    try:
        p.stdin.write(cmd + "\n"); p.stdin.flush()
    except Exception as e:
        print("send failed", e)
    time.sleep(wait)

probes = [
    ("execute in douluo:boss_arena run forceload add -8 -8 8 8", 1.5),
    ("execute in douluo:boss_arena run fill -6 26 -6 6 26 8 minecraft:air", 0.6),
    ("execute in douluo:boss_arena run fill -6 25 -6 6 25 8 minecraft:smooth_stone", 0.6),
    ("execute in douluo:boss_arena positioned 0.5 26 4.5 run function douluo:gameplay/boss/spawn_bi_dong", 1.0),
    ("execute in douluo:boss_arena if entity @e[tag=dl_boss_bi_dong] run say BOSS_OK", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] ActiveEffects", 0.5),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] HandItems", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_boss_bi_dong,limit=1] ArmorItems", 0.4),
    ("execute in douluo:boss_arena if entity @e[type=minecraft:item_display,tag=dl_boss_model_bi_dong] run say BOSS_MODEL_OK", 0.4),
    ("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.5),
    ("execute in douluo:boss_arena positioned 0.5 26 -8.5 run douluo_beast spawn ghost_wolf", 1.0),
    ("execute in douluo:boss_arena if entity @e[tag=dl_soulbeast] run say BEAST_OK", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] ActiveEffects", 0.5),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] HandItems", 0.4),
    ("execute in douluo:boss_arena run data get entity @e[tag=dl_soulbeast,limit=1] ArmorItems", 0.4),
    ("douluo_beast clear", 0.5),
    ("execute in douluo:slaughter_city run forceload add -8 -8 8 48", 1.0),
    # 测试服旧世界竞技场中心没有地板；先临时铺一块测试平台，验证宿主与 NBT 本身正常
    ("execute in douluo:slaughter_city run fill -4 38 -4 4 39 12 minecraft:smooth_stone", 0.8),
    ("execute in douluo:slaughter_city run fill -4 40 -4 4 43 12 minecraft:air", 0.8),
    ("execute in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_t1", 1.0),
    ("execute in douluo:slaughter_city if entity @e[tag=dl_shalu_opp_t1] run say OPP_T1_OK", 0.4),
    ("execute in douluo:slaughter_city run data get entity @e[tag=dl_shalu_opp_t1,limit=1] ActiveEffects", 0.5),
    ("execute in douluo:slaughter_city run data get entity @e[tag=dl_shalu_opp_t1,limit=1] Passengers", 0.6),
    ("execute in douluo:slaughter_city if entity @e[type=minecraft:item_display,tag=dl_shalu_opp_model_t1] run say OPP_MODEL_OK", 0.4),
    ("execute in douluo:slaughter_city run data get entity @e[tag=dl_shalu_opp_t1,limit=1] Pos", 0.4),
    ("execute in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_t3", 0.8),
    ("execute in douluo:slaughter_city if entity @e[tag=dl_shalu_opp_t3] run say OPP_T3_OK", 0.4),
    ("execute in douluo:slaughter_city run function douluo:gameplay/shalu/arena_watch", 0.5),
    ("execute in douluo:slaughter_city run function douluo:gameplay/shalu/help", 0.5),
    ("reload", 4.0),
    ("stop", 1.0),
]
for cmd, w in probes:
    send(cmd, w)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
t = threading.Thread(target=reader, daemon=True); t.join(timeout=2)
print("exit", p.returncode)

bad_keys = ["ERROR", "Exception", "Failed", "Couldn't", "Could not", "Unknown or incomplete", "parse", "Mixin apply", "Invalid", "No such",
            "Expected", "Trailing data", "Unknown function"]
print("\n===== interesting log lines =====")
for l in lines:
    if any(k in l for k in bad_keys) or any(tag in l for tag in ["_OK", "ActiveEffects", "HandItems", "ArmorItems", "Pos", "transformation", "Passengers", "Done ("]):
        print(l[:700])