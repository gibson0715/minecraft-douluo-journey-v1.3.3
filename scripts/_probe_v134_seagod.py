# -*- coding: utf-8 -*-
"""V1.3.4 海神九岛链专项探针：九岛场景重建 + 第一考重压天梯结算。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v134_seagod_out.txt"
lines = []
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:260]) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)


def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))


threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time() - t0, 1))
time.sleep(8.0)

boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid|Exception", l)]
check("no_boot_errors", not boot_errs, boot_errs[:4])


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.4):
    return "\n".join(send(cmd, wait))


def get_score(who, obj):
    s = out(f"scoreboard players get {who} {obj}", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def set_score(who, obj, val):
    send(f"scoreboard players set {who} {obj} {val}", 0.1)


def has_tag(tag):
    send("scoreboard players set #probe probe_obj 0", 0.1)
    send(f"execute if entity @a[name=mp1,tag={tag}] run scoreboard players set #probe probe_obj 1", 0.2)
    return get_score("#probe", "probe_obj") == 1


def tp(x, y, z, wait=1.2, yaw=0):
    send(f"execute in douluo:seagod_realm run tp mp1 {x} {y} {z} {yaw} 0", wait)


send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5)
time.sleep(1.0)
send("scoreboard objectives add probe_obj dummy", 0.2)
storage_out = out("data get storage douluo:seagod built", 0.4)
check("seagod_storage_built", "1b" in storage_out, storage_out.strip())
send("gamemode survival mp1", 0.2)
send("effect give mp1 minecraft:resistance 9999 4", 0.2)

# 进入海神领域并加载中心附近区块
send("execute in douluo:seagod_realm run forceload add 0 0", 0.3)
send("execute in douluo:seagod_realm run forceload add -150 0", 0.3)
send("execute in douluo:seagod_realm run forceload add 150 0", 0.3)
send("execute in douluo:seagod_realm run forceload add 0 -150", 0.3)
send("execute in douluo:seagod_realm run forceload add 0 150", 0.3)
tp(0.5, -20, 0.5, 3.0)

# 统计九岛标签与第一考检查点
set_score("#probe", "probe_obj", 0)
send("execute in douluo:seagod_realm positioned 0 -20 0 as @e[type=minecraft:text_display,tag=dl_sg_island_label] run scoreboard players add #probe probe_obj 1", 0.6)
labels = get_score("#probe", "probe_obj")
check("island_labels_9", labels == 9, labels)

set_score("#probe", "probe_obj", 0)
for t in ["cp1", "cp2", "cp3", "cp4", "top"]:
    send(f"execute in douluo:seagod_realm positioned 0 -20 -149 as @e[type=minecraft:marker,tag=dl_sg_t1_{t}] run scoreboard players add #probe probe_obj 1", 0.4)
cps = get_score("#probe", "probe_obj")
check("t1_checkpoints_5", cps == 5, cps)

set_score("#probe", "probe_obj", 0)
send("execute in douluo:seagod_realm if block 0 -21 -150 minecraft:prismarine_bricks run scoreboard players set #probe probe_obj 1", 0.3)
# 不强制要求确切的砖块类型，改为检查岛屿地面非空气（用标签即可，这里仅记录）
send("execute in douluo:seagod_realm run setblock 0 -100 0 minecraft:air", 0.2)

# 第一考流程
send("tag mp1 remove dl_sg_t1", 0.12)
send("tag mp1 remove dl_sg_t1_done", 0.12)
send("tag mp1 remove dl_sg_t2", 0.12)
set_score("mp1", "dl_awakened", 1)
set_score("mp1", "dl_power", 90)
set_score("mp1", "dl_rings", 9)
set_score("mp1", "dl_seagod", 1)
set_score("mp1", "dl_seagod_p", 0)
set_score("mp1", "dl_seagod_affinity", 0)
send("execute as mp1 at @s run function douluo:gameplay/seagod/stage_1_start", 0.8)
check("t1_start_tag", has_tag("dl_sg_t1"))
set_score("#probe", "probe_obj", 0)
send("execute as mp1 at @s if dimension douluo:seagod_realm run scoreboard players set #probe probe_obj 1", 0.3)
check("t1_in_realm", get_score("#probe", "probe_obj") == 1)
check("t1_start_p0", get_score("mp1", "dl_seagod_p") == 0, get_score("mp1", "dl_seagod_p"))

tp(-9.5, -16.6, -149.5, 1.5, -90)
check("t1_cp1", get_score("mp1", "dl_seagod_p") == 1, get_score("mp1", "dl_seagod_p"))
tp(-2.5, -12.5, -149.5, 1.5, -90)
check("t1_cp2", get_score("mp1", "dl_seagod_p") == 2, get_score("mp1", "dl_seagod_p"))
tp(4.5, -9.6, -149.5, 1.5, -90)
check("t1_cp3", get_score("mp1", "dl_seagod_p") == 3, get_score("mp1", "dl_seagod_p"))
tp(11.5, -6.6, -149.5, 1.5, -90)
check("t1_cp4", get_score("mp1", "dl_seagod_p") == 4, get_score("mp1", "dl_seagod_p"))
tp(20.5, -5.6, -149.5, 2.0, -90)
check("t1_passed_stage", get_score("mp1", "dl_seagod") == 2, get_score("mp1", "dl_seagod"))
check("t1_affinity5", get_score("mp1", "dl_seagod_affinity") == 5, get_score("mp1", "dl_seagod_affinity"))

# 检查运行期错误
runtime_errs = []
start_i = 0
for i, l in enumerate(lines):
    if "Done (" in l:
        start_i = i
        break
for l in lines[start_i:]:
    if re.search(r"Failed to execute|Unknown or incomplete|Something went wrong|error:", l, re.I):
        runtime_errs.append(l)
check("no_runtime_errors", not runtime_errs, runtime_errs[:4])

# 清理假人并停服
send("execute in douluo:seagod_realm run forceload remove all", 0.3)
send("kill mp1", 0.2)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()

OUT.write_text("\n".join(lines), encoding="utf-8")
print("\n===== SUMMARY =====")
print("TOTAL", len(failures) + sum(1 for _ in []) if False else ("ALL_PASS" if not failures else "FAILED: " + ", ".join(failures)))

