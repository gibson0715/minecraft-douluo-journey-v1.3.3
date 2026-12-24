# -*- coding: utf-8 -*-
"""启动 Fabric 测试服务端，通过控制台发送探针命令，检查运行时行为并收集日志。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_out.log"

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

# wait for done
start = time.time()
while time.time() - start < 90 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")


def send(cmd, wait=0.7):
    print(">>>", cmd)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


probes = [
    ("forceload add -1838 526 -1806 558", 1.0),
    ("forceload add 620 2020 800 2100", 1.0),
    ("execute in douluo:slaughter_city run forceload add -20 310 20 350", 2.0),
    ("execute in minecraft:overworld if entity @e[type=minecraft:villager,tag=dl_npc] run say NPC_ANY_OK", 0.5),
    ("execute in minecraft:overworld if entity @e[type=minecraft:villager,tag=dl_npc_shenghun_guide] run say NPC_SHENGHUN_OK", 0.5),
    ("execute in douluo:slaughter_city if entity @e[type=minecraft:villager,tag=dl_npc_shalu_warden] run say NPC_SHALU_OK", 0.5),
    ("execute in minecraft:overworld run data get entity @e[type=minecraft:villager,tag=dl_npc_shenghun_guide,limit=1] Offers.Recipes", 0.5),
    ("execute in minecraft:overworld run data get entity @e[type=minecraft:villager,tag=dl_npc_shenghun_guide,limit=1] CustomName", 0.5),
    ("team list dl_peace", 0.5),
    ("summon minecraft:marker 0 -59 0 {Tags:[\"probe\"]}", 0.5),
    ("execute as @e[type=minecraft:marker,tag=probe,limit=1] at @s run function douluo:gameplay/boss/do_titan_ape", 1.0),
    ("execute if entity @e[tag=dl_boss_titan_ape] run say BOSS_TITAN_OK", 0.5),
    ("execute if entity @e[type=minecraft:item_display,tag=dl_boss_model_titan_ape] run say MODEL_TITAN_OK", 0.5),
    ("data get entity @e[tag=dl_boss_titan_ape,limit=1] Health", 0.5),
    ("data get entity @e[tag=dl_boss_titan_ape,limit=1] CustomName", 0.5),
    ("data get entity @e[type=minecraft:item_display,tag=dl_boss_model_titan_ape,limit=1] item", 0.5),
    ("kill @e[tag=dl_boss_titan_ape]", 2.5),
    ("execute unless entity @e[tag=dl_boss_anchor_titan_ape] run say ANCHOR_CLEARED", 0.5),
    ("execute unless entity @e[type=minecraft:item_display,tag=dl_boss_model_titan_ape] run say MODEL_CLEARED", 0.5),
    ("execute if entity @e[type=minecraft:item] run say LOOT_ITEMS_EXIST", 0.5),
    ("execute as @e[type=minecraft:marker,tag=probe,limit=1] at @s run function douluo:gameplay/boss/do_deep_sea_whale", 1.0),
    ("execute if entity @e[tag=dl_boss_deep_sea_whale] run say BOSS_WHALE_OK", 0.5),
    ("kill @e[tag=dl_boss_deep_sea_whale]", 2.5),
    ("execute as @e[type=minecraft:marker,tag=probe,limit=1] at @s run function douluo:gameplay/boss/do_tang_hao", 1.0),
    ("execute if entity @e[tag=dl_boss_tang_hao] run say BOSS_TANGHAO_OK", 0.5),
    ("data get entity @e[tag=dl_boss_tang_hao,limit=1] HandItems[0]", 0.5),
    ("kill @e[tag=dl_boss_tang_hao]", 2.5),
    ("execute as @e[type=minecraft:marker,tag=probe,limit=1] at @s run function douluo:gameplay/setup/world_npcs", 0.5),
    ("function douluo:gameplay/setup/world_npcs", 0.5),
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