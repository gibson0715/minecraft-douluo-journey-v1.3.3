# -*- coding: utf-8 -*-
"""V1.4.0 神域与六神试炼探针：维度/建筑/标记、资格门槛、修罗试炼全流程、食神五味台、九彩九瓣、退出神域。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v140_out.txt"
lines = []
failures = []

def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:300]) if detail else ""), flush=True)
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
time.sleep(12.0)

boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid|Exception", l)]
check("no_boot_errors", not boot_errs, boot_errs[:4])

def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)
    return lines[i:]
def out(cmd, wait=0.4): return "\n".join(send(cmd, wait))
def get_score(who, obj):
    s = out(f"scoreboard players get {who} {obj}", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None
def set_score(who, obj, val): send(f"scoreboard players set {who} {obj} {val}", 0.1)
def has_tag(tag):
    set_score("#probe", "probe_obj", 0)
    send(f"execute if entity @a[name=mp2,tag={tag}] run scoreboard players set #probe probe_obj 1", 0.2)
    return get_score("#probe", "probe_obj") == 1
def count_entities(dim, selector):
    set_score("#probe", "probe_obj", 0)
    send(f"execute in {dim} positioned 0 -20 0 as @e[{selector}] run scoreboard players add #probe probe_obj 1", 0.5)
    return get_score("#probe", "probe_obj")

send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player mp2 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp2", 0.2)
send("effect give mp2 minecraft:resistance 9999 9", 0.3)

# 1) 神域构建与建筑/标记
storage_out = out("data get storage douluo:god_realm built", 0.4)
check("god_realm_built", "1b" in storage_out, storage_out.strip())
send("execute in douluo:god_realm run forceload add -64 -74 64 58", 0.8)
check("god_labels_6", count_entities("douluo:god_realm", "type=minecraft:text_display,tag=dl_god_label") == 6, count_entities("douluo:god_realm", "type=minecraft:text_display,tag=dl_god_label"))
markers = count_entities("douluo:god_realm", "type=minecraft:marker,tag=dl_god_decor")
check("god_markers_24", markers == 24, markers)
set_score("#probe", "probe_obj", 0)
send("execute in douluo:god_realm unless block 0 -21 0 minecraft:air run scoreboard players set #probe probe_obj 1", 0.3)
check("god_floor_built", get_score("#probe", "probe_obj") == 1)

# 清空旧假人状态
for t in ["dl_killing_domain_awakened", "dl_god", "dl_god_asura", "dl_god_ring_pending", "dl_gt_asura_boss_spawned"]:
    send(f"tag mp2 remove {t}", 0.1)
for s in ["dl_god_done", "dl_god_id", "dl_god_trial", "dl_god_trial_p", "dl_god_ring", "dl_god_skill"]:
    set_score("mp2", s, 0)
set_score("mp2", "dl_awakened", 1)
set_score("mp2", "dl_power", 90)
set_score("mp2", "dl_rings", 9)
set_score("mp2", "dl_story", 14)
send("execute in minecraft:overworld run tp mp2 -1822 66 542 0 0", 0.4)

# 2) 门槛检查：主线未完结不能开启
send("execute as mp2 run function douluo:gameplay/god/trial_start_asura", 0.6)
check("gate_story_blocked", get_score("mp2", "dl_god_trial") == 0, get_score("mp2", "dl_god_trial"))

# 3) 修罗试炼全流程
set_score("mp2", "dl_story", 15)
send("tag mp2 add dl_killing_domain_awakened", 0.15)
send("execute as mp2 run function douluo:gameplay/god/trial_start_asura", 0.8)
check("asura_started", get_score("mp2", "dl_god_trial") == 2, get_score("mp2", "dl_god_trial"))
set_score("#probe", "probe_obj", 0)
send("execute as mp2 at @s if dimension douluo:god_realm run scoreboard players set #probe probe_obj 1", 0.3)
check("asura_in_god_realm", get_score("#probe", "probe_obj") == 1)

def tp_god(x, y, z, wait=0.6, yaw=180):
    send(f"execute in douluo:god_realm run tp mp2 {x} {y} {z} {yaw} 0", wait)

tp_god(-55.5, -20, -15.5)
tp_god(-39.5, -20, -15.5)
check("asura_s2", get_score("mp2", "dl_god_trial_p") == 2, get_score("mp2", "dl_god_trial_p"))
tp_god(-47.5, -20, -24.5, 1.0)
check("asura_s3", get_score("mp2", "dl_god_trial_p") == 3, get_score("mp2", "dl_god_trial_p"))
check("asura_boss_spawned", count_entities("douluo:god_realm", "type=minecraft:ravager,tag=dl_gt_asura_boss") == 1)
hp_out = out("execute in douluo:god_realm run data get entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] Health", 0.4)
m = re.search(r"entity data: ([0-9.]+)f", hp_out)
check("asura_boss_hp", bool(m and float(m.group(1)) >= 11000), hp_out[-90:])
send("kill @e[type=minecraft:ravager,tag=dl_gt_asura_boss]", 1.5)
check("asura_passed_trial", get_score("mp2", "dl_god_trial") == 0, get_score("mp2", "dl_god_trial"))
check("asura_god_id2", get_score("mp2", "dl_god_id") == 2, get_score("mp2", "dl_god_id"))
check("asura_god_done", get_score("mp2", "dl_god_done") == 1, get_score("mp2", "dl_god_done"))
check("asura_tag", has_tag("dl_god_asura"))

# 4) 重置后测试食神五味台
for t in ["dl_god", "dl_god_asura", "dl_god_ring_pending"]:
    send(f"tag mp2 remove {t}", 0.1)
for s in ["dl_god_done", "dl_god_id", "dl_god_trial", "dl_god_trial_p", "dl_god_ring", "dl_god_skill"]:
    set_score("mp2", s, 0)
send("execute in minecraft:overworld run tp mp2 -490 68 665 0 0", 0.4)
send("clear mp2", 0.2)
for it in ["minecraft:bread", "minecraft:cooked_beef", "minecraft:golden_apple", "minecraft:cake", "minecraft:honey_bottle"]:
    send(f"give mp2 {it} 1", 0.15)
send("execute as mp2 run function douluo:gameplay/god/trial_start_food", 0.9)
check("food_started", get_score("mp2", "dl_god_trial") == 5, get_score("mp2", "dl_god_trial"))
check("food_no_auto_consume", get_score("mp2", "dl_god_trial_p") == 0, get_score("mp2", "dl_god_trial_p"))
tp_god(30.5, -20, 50.5, 0.65)
check("food_s1", get_score("mp2", "dl_god_trial_p") == 1, get_score("mp2", "dl_god_trial_p"))
tp_god(38.5, -20, 44.5, 0.65); tp_god(35.5, -20, 35.5, 0.65); tp_god(25.5, -20, 35.5, 0.65); tp_god(22.5, -20, 44.5, 1.0)
check("food_passed", get_score("mp2", "dl_god_id") == 5 and get_score("mp2", "dl_god_done") == 1,
      (get_score("mp2", "dl_god_id"), get_score("mp2", "dl_god_done")))

# 5) 重置后测试九彩九瓣（顺序踏瓣）
for t in ["dl_god", "dl_god_ring_pending"]:
    send(f"tag mp2 remove {t}", 0.1)
for s in ["dl_god_done", "dl_god_id", "dl_god_trial", "dl_god_trial_p"]:
    set_score("mp2", s, 0)
send("clear mp2", 0.2)
for it in ["red_dye", "orange_dye", "yellow_dye", "lime_dye", "blue_dye", "purple_dye", "magenta_dye", "cyan_dye", "pink_dye"]:
    send(f"give mp2 minecraft:{it} 1", 0.12)
send("execute as mp2 run function douluo:gameplay/god/trial_start_jiucai", 0.9)
check("jiucai_started", get_score("mp2", "dl_god_trial") == 6, get_score("mp2", "dl_god_trial"))
ji = [(0.5,-48.5),(-5.5,-50.5),(-7.5,-56.5),(-6.5,-61.5),(-2.5,-65.5),(3.5,-65.5),(7.5,-61.5),(8.5,-56.5),(6.5,-50.5)]
for i,(x,z) in enumerate(ji, start=1):
    tp_god(x, -20, z, 0.65)
    if i in (1,3,6,9):
        check(f"jiucai_step_{i}", get_score("mp2", "dl_god_trial_p") == i or get_score("mp2", "dl_god_id") == 6,
              get_score("mp2", "dl_god_trial_p"))
check("jiucai_passed", get_score("mp2", "dl_god_id") == 6 and get_score("mp2", "dl_god_done") == 1,
      (get_score("mp2", "dl_god_id"), get_score("mp2", "dl_god_done")))

# 6) 退出神域函数：保留进度回主世界
for s in ["dl_god_done", "dl_god_id", "dl_god_trial", "dl_god_trial_p"]:
    set_score("mp2", s, 0)
send("tag mp2 add dl_killing_domain_awakened", 0.1)
send("execute as mp2 run function douluo:gameplay/god/trial_start_asura", 0.7)
send("execute as mp2 run function douluo:gameplay/dungeon/exit_god_realm", 0.7)
set_score("#probe", "probe_obj", 0)
send("execute as mp2 at @s if dimension minecraft:overworld run scoreboard players set #probe probe_obj 1", 0.3)
check("exit_to_overworld", get_score("#probe", "probe_obj") == 1)
check("exit_keeps_trial", get_score("mp2", "dl_god_trial") == 2, get_score("mp2", "dl_god_trial"))

runtime_errs = []
start_i = 0
for i, l in enumerate(lines):
    if "Done (" in l:
        start_i = i; break
for l in lines[start_i:]:
    if re.search(r"Failed to execute|Unknown or incomplete|Something went wrong|error:", l, re.I):
        runtime_errs.append(l)
check("no_runtime_errors", not runtime_errs, runtime_errs[:5])

send("execute in douluo:god_realm run forceload remove all", 0.3)
send("kill mp2", 0.2)
send("stop", 2.0)
try: p.wait(timeout=30)
except Exception: p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
print("FAILURES:", failures if failures else "NONE")