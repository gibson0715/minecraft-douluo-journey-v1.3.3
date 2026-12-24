# -*- coding: utf-8 -*-
"""v17E 两段式探针：
A) 启动 → 重播 setup/world_story_npcs 复原 26 个剧情 NPC → 在武魂城额外塞 2 份重复的比比东模型/名牌/marker → 停服；
B) 纯启动 → 等 8 秒（期间 load 的 forceload→schedule 40t 自动去重应完成）→ forceload query → 停服；
C) 扫描存档：应看到每个剧情 NPC 仅 1 份（比比东模型 1 份、CMD 7001）。
"""
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"


def run(tag, cmds_after_done, extra_wait=0.0):
    log = SRV / f"probe_{tag}.log"
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", bufsize=1)
    lines = []

    def reader():
        with open(log, "w", encoding="utf-8") as f:
            for line in p.stdout:
                lines.append(line.rstrip("\n"))
                f.write(line)
                f.flush()

    threading.Thread(target=reader, daemon=True).start()
    start = time.time()
    while time.time() - start < 180 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print(f"[{tag}] started {round(time.time() - start, 1)}s", flush=True)
    time.sleep(extra_wait)
    for c, w in cmds_after_done:
        print(f"[{tag}] >>>", c[:160], flush=True)
        p.stdin.write(c + "\n")
        p.stdin.flush()
        time.sleep(w)
    p.stdin.write("stop\n")
    p.stdin.flush()
    try:
        p.wait(timeout=40)
    except Exception:
        p.kill()
    print(f"\n[{tag}] interesting log:")
    for l in lines:
        if any(k in l for k in ("force loaded", "force load", "No chunks", "Executed 308", "Killed ", "died", "ERROR", "Exception",
                                "Unknown", "Summoned", "Test ", "score", "has ", "v17", "Parsing")):
            print("   ", l[:400])
    return lines


MODEL = ('{Tags:["dl_story_model","dl_story_model_bi_dong","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,'
         'tag:{CustomModelData:7001}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],'
         'right_rotation:[0f,0f,0f,1f],scale:[0.98f,0.98f,0.98f]},view_range:32.0f}')
A = [
    ("function douluo:gameplay/setup/world_story_npcs", 1.5),
    ("forceload add 3584 893", 1.2),
    (f"execute in minecraft:overworld run summon minecraft:item_display 3584.3 101.49 893 {MODEL}", 0.25),
    (f"execute in minecraft:overworld run summon minecraft:item_display 3583.7 101.49 893.2 {MODEL}", 0.25),
    ('execute in minecraft:overworld run summon minecraft:marker 3584.2 101 893 {Tags:["dl_story_npc","dl_story_bi_dong","dl_v15"]}', 0.25),
    ('execute in minecraft:overworld run summon minecraft:text_display 3584 103.19 893 {Tags:["dl_story_name","dl_story_name_bi_dong","dl_v15"],text:\'{"text":"x"}\'}', 0.25),
    ("execute in minecraft:overworld store result score #m dl_dbg if entity @e[type=minecraft:item_display,tag=dl_story_model_bi_dong]", 0.3),
]
run("v17e_seed", A)

B = [
    ("forceload query", 0.6),
]
run("v17e_auto", B, extra_wait=8.0)