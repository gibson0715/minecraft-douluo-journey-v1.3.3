# -*- coding: utf-8 -*-
"""v34 探针：饱食度常满 Mixin + 数据包 tick 节流优化回归 + 160 魂技蓝耗/冷却全量校验。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v34.log"
COST = {1: 8, 2: 12, 3: 18, 4: 30, 5: 36, 6: 44, 7: 52, 8: 62, 9: 78, 10: 100}
CD = {1: 40, 2: 80, 3: 120, 4: 200, 5: 280, 6: 340, 7: 400, 8: 480, 9: 600, 10: 800}

p = subprocess.Popen([JAVA, "-Ddouluo.boss.debug=true", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []


def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()


threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - start, 1), flush=True)
time.sleep(6.0)


def send(cmd, wait=0.04):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def say(tag, wait=0.04):
    send("say @@MARK " + tag, wait)


def dump_food(tag):
    send(f"say @@MARK {tag}_FOOD", 0.04)
    send("data get entity Bot foodLevel", 0.06)
    send(f"say @@MARK {tag}_SAT", 0.04)
    send("data get entity Bot foodSaturationLevel", 0.06)
    send(f"say @@MARK {tag}_EXH", 0.04)
    send("data get entity Bot foodExhaustionLevel", 0.06)


send("say @@V34_START", 0.2)
send("gamerule doMobSpawning false", 0.1)
send("gamerule doWeatherCycle false", 0.1)
send("scoreboard objectives remove dl_probe", 0.1)
send("scoreboard objectives add dl_probe dummy", 0.1)
for k in ("#m0", "#m1", "#cost", "#cd"):
    send(f"scoreboard players set {k} dl_probe 0", 0.02)
send("player Bot kill", 0.2)
send("player Bot spawn", 1.8)
send("gamemode survival Bot", 0.15)
send("execute in minecraft:overworld run tp Bot 1150 90 -2981 180 0", 0.25)
send("effect give Bot minecraft:resistance infinite 4 true", 0.12)
send("effect clear Bot", 0.08)

# ---------------- T0 饱食度锁定 ----------------
dump_food("T0_BASE")
send("effect give Bot minecraft:hunger infinite 255 true", 0.15)
time.sleep(3.2)
dump_food("T0_HUNGER255")
send("effect clear Bot minecraft:hunger", 0.1)
send("data merge entity Bot {foodLevel:2,foodSaturationLevel:0.0f,foodExhaustionLevel:0.0f}", 0.2)
time.sleep(1.0)
dump_food("T0_LOW_RESET")
send("effect give Bot minecraft:speed infinite 4 true", 0.1)
time.sleep(1.0)
dump_food("T0_SPEED")

# ---------------- T1 数据包优化分支回归 ----------------
send("scoreboard players set #arena dl_arena_busy 0", 0.08)
send("scoreboard players set #arena dl_arena_stage 7", 0.08)
time.sleep(0.4)
say("T1_IDLE_STAGE", 0.04)
send("scoreboard players get #arena dl_arena_stage", 0.1)
send("scoreboard players set #arena dl_arena_busy 1", 0.08)
send("scoreboard players set #arena dl_arena_stage 0", 0.08)
time.sleep(0.4)
say("T1_BUSY_AUTO_RESET", 0.04)
send("scoreboard players get #arena dl_arena_busy", 0.1)
send("execute as Bot at @s run function douluo:gameplay/story/scan", 0.15)
send("execute as Bot at @s run function douluo:gameplay/pvp/check", 0.12)
send("function douluo:gameplay/wuhun/cleanup", 0.2)
send("execute if score #tick dl_tick matches 1 run function douluo:gameplay/story/scan", 0.1)

# ---------------- T2 全量 160 魂技：蓝耗 + 冷却 ----------------
send("execute in douluo:boss_arena run forceload add -24 -24 24 24", 1.2)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.35)
send("execute in douluo:boss_arena run fill -20 150 -20 20 150 20 minecraft:barrier", 0.3)
send("execute in douluo:boss_arena run fill -20 151 -20 20 158 20 minecraft:air", 0.25)
send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.3)
send("tag Bot add dl_in_arena", 0.05)
SETUP = [
    ("dl_awakened", 1), ("dl_wuhun", 1), ("dl_power", 99), ("dl_cap", 99), ("dl_realm", 9),
    ("dl_joined", 1), ("dl_trigger", 0), ("dl_mana", 218), ("dl_mana_regen", 0),
    ("dl_rings", 9), ("dl_ring_bonus", 0), ("dl_xtg", 1),
]
for k, v in SETUP:
    send(f"scoreboard players set Bot {k} {v}", 0.03)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.02)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.02)
    send(f"scoreboard players set Bot dl_ringyr{i} 1", 0.02)
for s in range(1, 11):
    send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.02)
send("scoreboard players enable Bot dl_trigger", 0.12)
send("effect give Bot minecraft:resistance infinite 4 true", 0.1)
send("execute as Bot run trigger dl_trigger set 41", 1.0)
send("scoreboard players set Bot dl_cd_skill1 0", 0.05)

for w in range(1, 17):
    send(f"scoreboard players set Bot dl_wuhun {w}", 0.05)
    for s in range(1, 11):
        send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.025)
        send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.025)
        send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.025)
        send("scoreboard players set Bot dl_mana 218", 0.025)
        send("scoreboard players set Bot dl_mana_regen 0", 0.025)
        send("execute store result score #m0 dl_probe run scoreboard players get Bot dl_mana", 0.025)
        send(f"execute as Bot run trigger dl_trigger set {40 + s}", 0.21)
        send("execute store result score #m1 dl_probe run scoreboard players get Bot dl_mana", 0.03)
        send("scoreboard players operation #cost dl_probe = #m0 dl_probe", 0.025)
        send("scoreboard players operation #cost dl_probe -= #m1 dl_probe", 0.025)
        send(f"execute store result score #cd dl_probe run scoreboard players get Bot dl_cd_skill{s}", 0.03)
        say(f"T2_{w}_{s}", 0.03)
        send("scoreboard players get #cost dl_probe", 0.035)
        send("scoreboard players get #cd dl_probe", 0.045)

time.sleep(1.0)
send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

text = "\n".join(lines)
print("\n===== KEY SUMMARY =====")

# T0 解析：每个标记后下一行 "has the following entity data: <值>"
def val_after(tag, key_hint):
    for i, l in enumerate(lines):
        if f"@@MARK {tag}" in l:
            for j in range(i + 1, min(i + 5, len(lines))):
                if "has the following entity data" in lines[j]:
                    v = lines[j].split("has the following entity data:", 1)[-1].strip()
                    return v
            return "NO_DATA"
    return "NO_MARK"

for tag in ("T0_BASE", "T0_HUNGER255", "T0_LOW_RESET", "T0_SPEED"):
    print(tag, "food=", val_after(tag + "_FOOD", "food"), "sat=", val_after(tag + "_SAT", "sat"), "exh=", val_after(tag + "_EXH", "exh"))
send_lines = [l for l in lines if "T0_LOW_RESET" in l or "foodLevel" in l]
for i, l in enumerate(lines):
    if "@@MARK T0_LOW_RESET_FOOD" in l or "@@MARK T0_LOW_RESET_SAT" in l or "@@MARK T0_LOW_RESET_EXH" in l:
        print("  raw:", l[:90], "=>", lines[i + 1][:120] if i + 1 < len(lines) else "")

# T1 优化分支解析
for tag in ("T1_IDLE_STAGE", "T1_BUSY_AUTO_RESET"):
    for i, l in enumerate(lines):
        if f"@@MARK {tag}" in l:
            for j in range(i + 1, min(i + 5, len(lines))):
                if "has the following entity data" in lines[j] or "has the following" in lines[j]:
                    print(tag, "=>", lines[j].split(":", 1)[-1].strip())
                    break
            break

# T2 解析
t2 = {}
for i, l in enumerate(lines):
    m = re.search(r"@@MARK T2_(\d+)_(\d+)\b", l)
    if not m:
        continue
    w, s = int(m.group(1)), int(m.group(2))
    cost = cdv = None
    for j in range(i + 1, min(i + 6, len(lines))):
        mc = re.search(r"#cost has (-?\d+) \[dl_probe\]", lines[j])
        if mc and cost is None:
            cost = int(mc.group(1))
        md = re.search(r"#cd has (-?\d+) \[dl_probe\]", lines[j])
        if md and cdv is None:
            cdv = int(md.group(1))
    if cost is not None or cdv is not None:
        t2[(w, s)] = (cost, cdv)
bad_cost = [(w, s, v, COST[s]) for (w, s), (v, _) in sorted(t2.items()) if v != COST[s]]
bad_cd = [(w, s, v, CD[s]) for (w, s), (_, v) in sorted(t2.items()) if v is None or not (CD[s] - 15 <= v <= CD[s])]
print("T2 parsed:", len(t2), "/ 160")
print("T2 bad_cost:", len(bad_cost), bad_cost[:15])
print("T2 bad_cd:", len(bad_cd), bad_cd[:15])
print("T2 missing:", [(w, s) for w in range(1, 17) for s in range(1, 11) if (w, s) not in t2][:20])

# 模组版本与 Mixin 状态
for l in lines:
    if "douluoui" in l and ("Loading" in l or "1.11.0" in l or "mixin" in l.lower()):
        print("MOD:", l[:200])

pats = ["Failed to load function", "Couldn't parse", "Unknown or incomplete command", "Invalid command",
        "Failed to execute", "Mixin apply error", "InvalidMixinException", "MixinTransformerError", "Exception",
        "ERROR"]
for pat in pats:
    hits = [x for x in lines if pat in x]
    print(f"ERR {pat}: {len(hits)}", hits[:2])
print("total lines:", len(lines))