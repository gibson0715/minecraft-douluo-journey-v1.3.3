# -*- coding: utf-8 -*-
"""V1.4.0 审计探针 2（修订）：用标签定位假人，验证
1) 阶段增益写入 BOSS NBT（speed/strength）
2) 狂暴阶段气场：场外每秒扣血、场内不掉血
3) 三阶段随从与结算清理
"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v140_audit2_out.txt"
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
while time.time() - t0 < 260 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time() - t0, 1))
time.sleep(9.0)


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.5):
    return "\n".join(send(cmd, wait))


def get_score(who, obj):
    s = out(f"scoreboard players get {who} {obj}", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def set_score(who, obj, val):
    send(f"scoreboard players set {who} {obj} {val}", 0.1)


def get_sel(obj):
    s = out(f"execute as @a[tag=probe_p] run scoreboard players get @s {obj}", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None

def probe_score():
    s = out("scoreboard players get #probe probe_obj", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else 0


def count(selector, dim="douluo:god_realm"):
    set_score("#probe", "probe_obj", 0)
    send(f"execute in {dim} positioned 0 -20 0 as @e[{selector}] run scoreboard players add #probe probe_obj 1", 0.5)
    return probe_score()


def hp(sel="@a[tag=probe_p,limit=1]"):
    s = out(f"data get entity {sel} Health", 0.4)
    m = re.search(r"entity data: ([0-9.]+)f", s)
    return float(m.group(1)) if m else None


send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player mp4 spawn", 2.5)
time.sleep(1.0)
send("tag @a add probe_p", 0.3)
send("gamemode survival @a[tag=probe_p]", 0.2)

# A) 傀儡 + effect NBT 路径
send("execute at @a[tag=probe_p] run summon minecraft:zombie ~ ~ ~ {Tags:[\"dl_probe_dummy\"],NoAI:1b,PersistenceRequired:1b}", 0.6)
send("effect give @e[tag=dl_probe_dummy] minecraft:speed 999999 1 true", 0.5)
full = out("data get entity @e[tag=dl_probe_dummy,limit=1]", 0.5)
check("effect_nbt_visible", ("speed" in full) or ("Speed" in full) or ("active_effects" in full), full[-200:])

# B) 修罗试炼：三阶段
for t in ["dl_killing_domain_awakened", "dl_god", "dl_god_asura", "dl_gt_p2", "dl_gt_p3"]:
    send(f"tag @a[tag=probe_p] remove {t}", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_god_done 0", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_god_id 0", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_god_trial 0", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_god_trial_p 0", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_awakened 1", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_power 90", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_rings 9", 0.1)
send("scoreboard players set @a[tag=probe_p] dl_story 15", 0.1)
send("execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]", 0.6)
send("execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss_add]", 0.6)
send("execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_god_boss]", 0.6)
send("execute as @a[tag=probe_p] run function douluo:gameplay/god/ensure_realm", 0.6)
for _w in range(150):
    st = out("data get storage douluo:god_realm built", 0.4)
    if "1b" in st and "loading" not in st:
        break
    time.sleep(2.0)
print("REALM_BUILT", out("data get storage douluo:god_realm built", 0.4)[-90:])
send("tag @a[tag=probe_p] add dl_killing_domain_awakened", 0.15)
send("execute as @a[tag=probe_p] run function douluo:gameplay/god/trial_start_asura", 0.9)
trial = get_sel("dl_god_trial")
print("REALM_MARKERS", count("type=minecraft:marker"))
check("asura_started", trial == 2, trial)

for x, y, z, w in [(-55.5, -20, -15.5, 0.7), (-39.5, -20, -15.5, 0.7), (-47.5, -20, -24.5, 1.1)]:
    send(f"execute as @a[tag=probe_p] at @s in douluo:god_realm run tp @s {x} {y} {z} 180 0", w)
print("MARKERS", count("type=minecraft:marker,tag=dl_gt_asura_s1"), count("type=minecraft:marker,tag=dl_gt_asura_s2"), count("type=minecraft:marker,tag=dl_gt_asura_s3"))
print("TRIALP", get_sel("dl_god_trial_p"))
print("MARK_ALL", count("type=minecraft:marker"))
bosses = count("type=minecraft:ravager,tag=dl_gt_asura_boss")
check("boss_spawned", bosses >= 1, bosses)

send("execute in douluo:god_realm run data modify entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] Health set value 7900f", 0.5)
time.sleep(1.2)
set_score("#probe", "probe_obj", 0)
send("execute if entity @a[tag=probe_p,tag=dl_gt_p2] run scoreboard players set #probe probe_obj 1", 0.3)
check("phase2_tag", probe_score() == 1)
adds = count("type=!minecraft:player,tag=dl_gt_boss_add")
check("phase2_adds", adds >= 4, adds)

send("execute in douluo:god_realm run data modify entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] Health set value 3900f", 0.5)
time.sleep(1.3)
set_score("#probe", "probe_obj", 0)
send("execute if entity @a[tag=probe_p,tag=dl_gt_p3] run scoreboard players set #probe probe_obj 1", 0.3)
check("phase3_tag", probe_score() == 1)
boss_fx = out("data get entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1]", 0.6)
low = boss_fx.lower()
check("boss_buff_nbt", "speed" in low and "strength" in low, boss_fx[-220:])
adds3 = count("type=!minecraft:player,tag=dl_gt_boss_add")
check("phase3_adds", adds3 >= 6, adds3)

# C) 场外每秒扣血 / 场内不掉血
send("effect clear @a[tag=probe_p]", 0.3)
send("kill @e[type=!minecraft:player,tag=dl_gt_boss_add]", 0.6)
send("execute in douluo:god_realm run data merge entity @e[type=minecraft:ravager,tag=dl_gt_asura_boss,limit=1] {NoAI:1b}", 0.5)
send("execute in douluo:god_realm run fill -50 -21 0 -46 -21 3 minecraft:stone", 0.4)
send("tag @a[tag=probe_p] remove dl_in_dialog", 0.2)
send("execute as @a[tag=probe_p] at @s in douluo:god_realm run tp @s -48.5 -20 1.5 0 0", 0.8)
dim = out("execute as @a[tag=probe_p] run data get entity @s Dimension", 0.4)
check("outside_still_in_realm", "god_realm" in dim, dim)
a0 = hp()
time.sleep(1.4)
a1 = hp()
check("arena_pressure_damage", bool(a0 and a1 and a1 < a0 - 3), (a0, a1, dim[-60:]))
send("execute as @a[tag=probe_p] at @s in douluo:god_realm run tp @s -48.5 -20 -15.5 0 0", 0.8)
send("effect give @a[tag=probe_p] minecraft:instant_health 1 20 true", 0.6)

b0 = hp()
time.sleep(2.4)
b1 = hp()
check("arena_inside_safe", bool(b0 and b1 and abs(b1 - b0) < 0.6), (b0, b1))
send("effect give @a[tag=probe_p] minecraft:instant_health 1 10 true", 0.4)

send("kill @e[type=!minecraft:player,tag=dl_gt_asura_boss]", 1.6)
check("trial_passed", get_sel("dl_god_id") == 2, get_sel("dl_god_id"))
check("adds_cleaned", count("type=!minecraft:player,tag=dl_gt_boss_add") == 0)

send("kill @a[tag=probe_p]", 0.3)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
print("FAILURES:", failures if failures else "NONE")
