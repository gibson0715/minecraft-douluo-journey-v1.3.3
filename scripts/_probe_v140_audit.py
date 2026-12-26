# -*- coding: utf-8 -*-
"""V1.4.0 审计轮探针：神域三阶段试炼（随从 / 狂暴 / 气场压制 / 离场清理）+ 函数装载无错误。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v140_audit_out.txt"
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
while time.time() - t0 < 260 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time() - t0, 1))
time.sleep(10.0)

boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Expected |Invalid|Exception", l)]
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


def probe_score():
    s = out("scoreboard players get #probe probe_obj", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else 0


def count(selector, dim="douluo:god_realm"):
    set_score("#probe", "probe_obj", 0)
    send(f"execute in {dim} positioned 0 -20 0 as @e[{selector}] run scoreboard players add #probe probe_obj 1", 0.5)
    return probe_score()


send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player mp3 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp3", 0.2)
send("effect give mp3 minecraft:resistance 9999 4", 0.3)

st = out("data get storage douluo:god_realm built", 0.4)
check("god_realm_built", "1b" in st, st.strip())

for t in ["dl_killing_domain_awakened", "dl_god", "dl_god_asura", "dl_gt_p2", "dl_gt_p3"]:
    send(f"tag mp3 remove {t}", 0.1)
for s in ["dl_god_done", "dl_god_id", "dl_god_trial", "dl_god_trial_p"]:
    set_score("mp3", s, 0)
set_score("mp3", "dl_awakened", 1)
set_score("mp3", "dl_power", 90)
set_score("mp3", "dl_rings", 9)
set_score("mp3", "dl_story", 15)
send("tag mp3 add dl_killing_domain_awakened", 0.15)
send("execute as mp3 run function douluo:gameplay/god/trial_start_asura", 0.9)
check("asura_started", get_score("mp3", "dl_god_trial") == 2, get_score("mp3", "dl_god_trial"))


def tp_god(x, y, z, wait=0.6):
    send(f"execute in douluo:god_realm run tp mp3 {x} {y} {z} 180 0", wait)


tp_god(-55.5, -20, -15.5)
tp_god(-39.5, -20, -15.5)
tp_god(-47.5, -20, -24.5, 1.0)
check("boss_spawned", count("type=minecraft:ravager,tag=dl_gt_asura_boss") == 1)

# 二阶段：血量 7900
send("execute in douluo:god_realm run data modify entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] Health set value 7900f", 0.4)
time.sleep(1.2)
set_score("#probe", "probe_obj", 0)
send("execute if entity @a[name=mp3,tag=dl_gt_p2] run scoreboard players set #probe probe_obj 1", 0.3)
check("phase2_tag", probe_score() == 1)
adds = count("type=!minecraft:player,tag=dl_gt_boss_add")
check("phase2_adds", adds >= 4, adds)

# 三阶段：血量 3900
send("execute in douluo:god_realm run data modify entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] Health set value 3900f", 0.4)
time.sleep(1.2)
set_score("#probe", "probe_obj", 0)
send("execute if entity @a[name=mp3,tag=dl_gt_p3] run scoreboard players set #probe probe_obj 1", 0.3)
check("phase3_tag", probe_score() == 1)
fx = out("execute in douluo:god_realm run data get entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] active_effects", 0.4)
check("phase3_buff", "minecraft:speed" in fx and "minecraft:strength" in fx, fx[-120:])

# 气场压制：远离中心 15 格
send("scoreboard objectives add probe_hp dummy", 0.2)
hp_before = out("execute in douluo:god_realm run data get entity @a[name=mp3,limit=1] Health", 0.4)
send("execute in douluo:god_realm run tp mp3 -48.5 -20 -1.5 0 0", 0.6)
time.sleep(2.2)
hp_after = out("execute in douluo:god_realm run data get entity @a[name=mp3,limit=1] Health", 0.4)
m1 = re.search(r"entity data: ([0-9.]+)f", hp_before)
m2 = re.search(r"entity data: ([0-9.]+)f", hp_after)
check("arena_pressure_damage", bool(m1 and m2 and float(m2.group(1)) < float(m1.group(1))),
      (m1.group(1) if m1 else "?", m2.group(1) if m2 else "?"))

# 击杀结算 + 随从清理
send("kill @e[type=!minecraft:player,tag=dl_gt_asura_boss]", 1.6)
check("trial_passed", get_score("mp3", "dl_god_trial") == 0 and get_score("mp3", "dl_god_id") == 2,
      (get_score("mp3", "dl_god_trial"), get_score("mp3", "dl_god_id")))
check("adds_cleaned", count("type=!minecraft:player,tag=dl_gt_boss_add") == 0, count("type=!minecraft:player,tag=dl_gt_boss_add"))

runtime_errs = []
start_i = 0
for i, l in enumerate(lines):
    if "Done (" in l:
        start_i = i
        break
for l in lines[start_i:]:
    if re.search(r"Failed to execute|Unknown or incomplete|Something went wrong|error:", l, re.I):
        runtime_errs.append(l)
check("no_runtime_errors", not runtime_errs, runtime_errs[:5])

send("execute in douluo:god_realm run forceload remove all", 0.3)
send("kill mp3", 0.2)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
print("FAILURES:", failures if failures else "NONE")
