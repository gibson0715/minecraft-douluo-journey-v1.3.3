# -*- coding: utf-8 -*-
"""v17H 端到端验证：R1 塞 2 份重复教皇模型后停服；R2 纯启动等 15s 停服；随后扫存档应：
overworld 22 个剧情 NPC 各 1 份（bi_dong 模型 1，CMD 7001）；slaughter_city 4 个 NPC 各 1 份。"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"

MODEL = ('{Tags:["dl_story_model","dl_story_model_bi_dong","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,'
         'tag:{CustomModelData:7001}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],'
         'right_rotation:[0f,0f,0f,1f],scale:[0.98f,0.98f,0.98f]},view_range:32.0f}')


def run(tag, cmds, wait_after_done):
    log = SRV / f"probe_{tag}.log"
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", bufsize=1)
    lines = []

    def rd():
        with open(log, "w", encoding="utf-8") as f:
            for line in p.stdout:
                lines.append(line.rstrip("\n"))
                f.write(line)
                f.flush()

    threading.Thread(target=rd, daemon=True).start()
    t0 = time.time()
    while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print(f"[{tag}] started {round(time.time() - t0, 1)}s")
    time.sleep(wait_after_done)
    for c, w in cmds:
        p.stdin.write(c + "\n")
        p.stdin.flush()
        time.sleep(w)
    p.stdin.write("stop\n")
    p.stdin.flush()
    try:
        p.wait(timeout=45)
    except Exception:
        p.kill()
    print(f"[{tag}] tail:")
    for l in lines[-14:]:
        print("   ", l[:220])


run("v17h_dupe", [
    (f"execute in minecraft:overworld run summon minecraft:item_display 3584.4 101.49 893 {MODEL}", 0.3),
    (f"execute in minecraft:overworld run summon minecraft:item_display 3583.6 101.49 893.1 {MODEL}", 0.3),
    ("execute in minecraft:overworld store result score #m dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong]", 0.3),
    ("scoreboard players get #m dl_dbg", 0.4),
], 15.0)

run("v17h_auto", [
    ("scoreboard players get #v17_dedupe dl_tick", 0.4),
    ("forceload query", 0.4),
    ("execute in minecraft:overworld store result score #m dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong]", 0.3),
    ("scoreboard players get #m dl_dbg", 0.4),
], 15.0)