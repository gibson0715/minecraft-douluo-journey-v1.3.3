# -*- coding: utf-8 -*-
"""v14 运行时探针 B：forceload 中心湖区块后验证巨兽 ensure / migrate / 6 倍体型。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v14b.log"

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
while time.time() - start < 120 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")

def send(cmd, wait=0.8):
    print(">>>", cmd)
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

probes = [
    ("execute in minecraft:overworld run forceload add 1976 414 1992 450", 2.0),
    ("execute in minecraft:overworld positioned 1984 75 422 run function douluo:gameplay/story/ensure_titan_ape", 1.0),
    ("execute in minecraft:overworld positioned 1984 74 442 run function douluo:gameplay/story/ensure_azure_bull_python", 1.0),
    ("execute in minecraft:overworld run data get entity @e[type=marker,tag=dl_story_titan_ape,limit=1] Pos", 0.5),
    ("execute in minecraft:overworld run data get entity @e[type=marker,tag=dl_story_titan_ape,limit=1] Tags", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,limit=1] transformation.scale", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_titan_ape,limit=1] item.tag.CustomModelData", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_model_azure_bull_python,limit=1] transformation.scale", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_name_titan_ape,limit=1] Pos", 0.5),
    ("execute in minecraft:overworld run data get entity @e[tag=dl_story_name_azure_bull_python,limit=1] Pos", 0.5),
    ("execute in minecraft:overworld run summon minecraft:marker 1984 76 422 {Tags:[\"dl_story_titan_ape\"]}", 0.5),
    ("execute in minecraft:overworld run function douluo:gameplay/story/migrate_v14_giants", 0.7),
    ("execute in minecraft:overworld unless entity @e[type=marker,tag=dl_story_titan_ape,tag=!dl_v14] run say OLD_MARKER_REMOVED", 0.4),
    ("execute in minecraft:overworld if entity @e[type=marker,tag=dl_story_titan_ape,tag=dl_v14] run say NEW_MARKER_KEPT", 0.4),
    ("execute in minecraft:overworld run data get entity @e[type=marker,tag=dl_story_titan_ape,tag=dl_v14,limit=1] Pos", 0.5),
    ("execute in minecraft:overworld run data get entity @e[type=marker,tag=dl_story_azure_bull_python,tag=dl_v14,limit=1] Pos", 0.5),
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
for l in lines:
    if any(k in l for k in ["_MARKER", "has the following entity data", "No entity", "ERROR", "Exception", "Mixin", "Failed", "Done ("]):
        print(l[:700])