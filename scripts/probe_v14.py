# -*- coding: utf-8 -*-
"""v14 运行时探针：验证 1.4.0 服务端 mixin 加载、魂兽命令、巨兽迁移与 6 倍体型。"""
import subprocess, threading, time, re
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v14.log"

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
    ("douluo_beast list", 0.8),
    ("execute in minecraft:overworld positioned 1966 71 422 run douluo_beast spawn ghost_wolf", 1.0),
    ("execute in minecraft:overworld if entity @e[tag=dl_soulbeast] run say BEAST_OK", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] ActiveEffects", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers", 0.6),
    ("execute in minecraft:overworld positioned 1966 71 422 run douluo_beast spawn mandala_snake", 1.0),
    ("execute in minecraft:overworld if entity @e[type=item_display,tag=dl_soulbeast_model] run say BEAST_MODEL_OK", 0.4),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_titan_ape,limit=1] Pos", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,limit=1] transformation.scale", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_azure_bull_python,limit=1] transformation.scale", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_name_titan_ape,limit=1] Pos", 0.5),
    ("execute in minecraft:overworld run summon minecraft:marker 10 70 10 {Tags:[\"dl_story_titan_ape\"]}", 0.5),
    ("execute in minecraft:overworld run function douluo:gameplay/story/migrate_v14_giants", 0.7),
    ("execute in minecraft:overworld if entity @e[type=marker,tag=dl_story_titan_ape,tag=!dl_v14] run say OLD_MARKER_LEFT", 0.4),
    ("execute in minecraft:overworld if entity @e[type=marker,tag=dl_story_titan_ape,tag=dl_v14] run say NEW_MARKER_KEPT", 0.4),
    ("execute in minecraft:overworld run data get entity @e[type=marker,tag=dl_story_titan_ape,tag=dl_v14,limit=1] Pos", 0.5),
    ("douluo_beast clear", 0.5),
    ("execute in minecraft:overworld unless entity @e[tag=dl_soulbeast] run say BEAST_CLEAR_OK", 0.4),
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

bad_keys = ["ERROR", "Exception", "Failed", "Couldn't", "Could not", "Unknown or incomplete", "parse", "Mixin apply",
            "Invalid", "No such", "Expected", "Trailing data", "Unknown function", "java.lang"]
print("\n===== interesting log lines =====")
for l in lines:
    if any(k in l for k in bad_keys) or any(tag in l for tag in ["_OK", "ActiveEffects", "Passengers", "Pos", "transformation.scale", "BEAST_CLEAR", "Done (", "douluo-ui", "SoulBeastManager", "SpawnHelper"]):
        print(l[:900])