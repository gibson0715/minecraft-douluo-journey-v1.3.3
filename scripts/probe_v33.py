# -*- coding: utf-8 -*-
"""v33 魂技体系探针（服务端 + Carpet 假人 Bot）
  T1 全量 16 武魂 × 10 槽 = 160 个魂技：逐一触发，校验冷却置位且蓝耗与 SKILL_MANA_COST 完全一致
  T2 实测强度曲线：昊天锤 1/4/5/7/10 槽对高血量木桩的实际掉血递增；w1s10 / w7s10 / w13s10 的增益/减益等级
  T3 旧 6~10 槽特效回收：等待 12 秒后 dl_skill6_fx / dl_break_cast 0 残留
  T4 日志错误扫描：数据包加载、解析、命令执行、Mixin 异常均为 0
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v33.log"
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


send("say @@V33_START", 0.2)
send("gamerule doMobSpawning false", 0.12)
send("gamerule doMobLoot false", 0.12)
send("gamerule doWeatherCycle false", 0.12)
send("scoreboard objectives remove dl_probe", 0.12)
send("scoreboard objectives add dl_probe dummy", 0.12)
for k in ("#m0", "#m1", "#cost", "#cd", "#hp0", "#hp1", "#loss", "#fx", "#mk"):
    send(f"scoreboard players set {k} dl_probe 0", 0.02)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -24 -24 24 24", 1.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.4)
send("execute in douluo:boss_arena run fill -20 150 -20 20 150 20 minecraft:barrier", 0.4)
send("execute in douluo:boss_arena run fill -20 151 -20 20 158 20 minecraft:air", 0.3)
send("execute in douluo:boss_arena positioned 0.5 151 5.5 run player Bot spawn", 1.6)
send("gamemode survival Bot", 0.2)
# Boss 战场 arena_watch 会把没有 dl_in_arena 标签的玩家传回主世界小镇；探针需锁定在战场内
send("tag Bot add dl_in_arena", 0.06)
send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.4)

# 探针数值：power=99 → 9 环合法（不会被 fix_illegal_rings 回退）、魂力上限 218、魂力伤害倍率 3.475；
# 9 环各 1 年 → 魂环总加成 0.1818；ringsp=0 → 属性倍率 1.0；综合倍率 ≈ 4.1068
SETUP = [
    ("dl_awakened", 1), ("dl_wuhun", 1), ("dl_power", 99), ("dl_cap", 99), ("dl_realm", 9),
    ("dl_joined", 1), ("dl_trigger", 0), ("dl_mana", 218), ("dl_mana_regen", 0),
    ("dl_rings", 9), ("dl_ring_bonus", 0), ("dl_xtg", 1),
]
for k, v in SETUP:
    send(f"scoreboard players set Bot {k} {v}", 0.035)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ring{i} 0", 0.025)
    send(f"scoreboard players set Bot dl_ringsp{i} 0", 0.025)
    send(f"scoreboard players set Bot dl_ringyr{i} 1", 0.025)
for s in range(1, 11):
    send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.025)
send("scoreboard players enable Bot dl_trigger", 0.15)
send("effect give Bot minecraft:resistance infinite 4 true", 0.15)
# 预热一枪，让登录/区块加载尖峰过去
send("execute as Bot run trigger dl_trigger set 41", 1.2)
send("scoreboard players set Bot dl_cd_skill1 0", 0.05)

# ---------------- T1 全量 160 魂技：蓝耗 + 冷却 ----------------
for w in range(1, 17):
    send(f"scoreboard players set Bot dl_wuhun {w}", 0.05)
    for s in range(1, 11):
        send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.025)
        send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.025)
        send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.025)
        send("scoreboard players set Bot dl_mana 218", 0.025)
        send("scoreboard players set Bot dl_mana_regen 0", 0.025)
        send("execute store result score #m0 dl_probe run scoreboard players get Bot dl_mana", 0.025)
        send(f"execute as Bot run trigger dl_trigger set {40 + s}", 0.22)
        send("execute store result score #m1 dl_probe run scoreboard players get Bot dl_mana", 0.03)
        send("scoreboard players operation #cost dl_probe = #m0 dl_probe", 0.025)
        send("scoreboard players operation #cost dl_probe -= #m1 dl_probe", 0.025)
        send(f"execute store result score #cd dl_probe run scoreboard players get Bot dl_cd_skill{s}", 0.03)
        say(f"T1_{w}_{s}", 0.03)
        send("scoreboard players get #cost dl_probe", 0.035)
        send("scoreboard players get #cd dl_probe", 0.045)

# ---------------- T2 实测伤害曲线与增益/减益等级 ----------------
COW_NBT = ('{NoAI:1b,Silent:1b,PersistenceRequired:1b,Invulnerable:0b,Tags:["dl_probe_dummy"],'
           'Attributes:[{Name:"minecraft:generic.max_health",Base:100000.0d}],Health:100000.0f}')


def cast_with_cow(w, s, name, effect_dump=False, cow_z=0.5):
    send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.06)
    send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.05)
    send("execute in douluo:boss_arena run fill 0 150 0 1 150 1 minecraft:barrier", 0.03)
    send(f"scoreboard players set Bot dl_wuhun {w}", 0.04)
    send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.04)
    send("scoreboard players set Bot dl_mana 218", 0.04)
    send("scoreboard players set Bot dl_mana_regen 0", 0.03)
    if effect_dump:
        send("effect clear Bot", 0.06)
    send(f"execute in douluo:boss_arena run summon minecraft:cow 0.5 151 {cow_z} {COW_NBT}", 0.06)
    time.sleep(0.35)
    send("tag Bot add dl_in_arena", 0.03)
    send("execute store result score #hp0 dl_probe run data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Health 100", 0.05)
    send("execute store result score #m0 dl_probe run scoreboard players get Bot dl_mana", 0.03)
    send(f"execute as Bot run trigger dl_trigger set {40 + s}", 0.45)
    send("execute store result score #hp1 dl_probe run data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] Health 100", 0.05)
    send("execute store result score #m1 dl_probe run scoreboard players get Bot dl_mana", 0.04)
    send("scoreboard players operation #loss dl_probe = #hp0 dl_probe", 0.03)
    send("scoreboard players operation #loss dl_probe -= #hp1 dl_probe", 0.03)
    say(f"T2_{name}", 0.04)
    send("scoreboard players get #loss dl_probe", 0.05)
    if effect_dump:
        say(f"T2_EFFBOT_{name}", 0.03)
        send("data get entity Bot ActiveEffects", 0.06)
        say(f"T2_EFFCOW_{name}", 0.03)
        send("data get entity @e[type=minecraft:cow,tag=dl_probe_dummy,limit=1] ActiveEffects", 0.06)
    send("execute in douluo:boss_arena run kill @e[type=minecraft:cow,tag=dl_probe_dummy]", 0.04)


for w, s, name, dump, cow_z in [
    (1, 1, "W1S1", False, 0.5),
    (1, 4, "W1S4", False, 0.5),
    (1, 5, "W1S5", False, 0.5),
    (1, 7, "W1S7", False, 0.5),
    (1, 10, "W1S10", True, 0.5),
    (7, 10, "W7S10", True, 0.5),
    (13, 10, "W13S10", True, 0.5),
    (4, 10, "W4S10", False, 0.5),
    (2, 1, "W2S1", False, 0.5),
    (8, 9, "W8S9", False, -8.5),  # 三段前向波：远段(14格)最高伤害 189.5
    (9, 10, "W9S10", False, 0.5),
    (11, 5, "W11S5", False, 0.5),
    (14, 10, "W14S10", False, 0.5),
    (15, 10, "W15S10", False, 0.5),
]:
    cast_with_cow(w, s, name, dump, cow_z)
    if dump:
        send("effect give Bot minecraft:resistance infinite 4 true", 0.05)

# ---------------- T3 特效回收 ----------------
say("T3_WAIT", 0.05)
time.sleep(12.0)
send("execute in douluo:boss_arena store result score #fx dl_probe if entity @e[tag=dl_skill6_fx]", 0.15)
say("T3_REMAIN_FX", 0.04)
send("scoreboard players get #fx dl_probe", 0.12)
send("execute in douluo:boss_arena store result score #mk dl_probe if entity @e[tag=dl_break_cast]", 0.15)
say("T3_REMAIN_BREAK_MARKERS", 0.04)
send("scoreboard players get #mk dl_probe", 0.12)

send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

text = "\n".join(lines)

print("\n===== KEY SUMMARY =====")
# T1 解析
t1 = {}
for i, l in enumerate(lines):
    m = re.search(r"@@MARK T1_(\d+)_(\d+)\b", l)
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
        t1[(w, s)] = (cost, cdv)
bad_cost = [(w, s, v, COST[s]) for (w, s), (v, _) in sorted(t1.items()) if v != COST[s]]
bad_cd = [(w, s, v, CD[s]) for (w, s), (_, v) in sorted(t1.items()) if v is None or not (CD[s] - 15 <= v <= CD[s])]
print("T1 parsed:", len(t1), "/ 160")
print("T1 bad_cost:", len(bad_cost), bad_cost[:15])
print("T1 bad_cd:", len(bad_cd), bad_cd[:15])
print("T1 missing:", [(w, s) for w in range(1, 17) for s in range(1, 11) if (w, s) not in t1][:20])

# T2 伤害
t2 = {}
for i, l in enumerate(lines):
    m = re.search(r"@@MARK T2_([A-Z0-9]+)\b", l)
    if m and not l.split("@@MARK")[-1].startswith(" T2_EFF"):
        name = m.group(1)
        for j in range(i + 1, min(i + 4, len(lines))):
            mm = re.search(r"#loss has (-?\d+) \[dl_probe\]", lines[j])
            if mm:
                t2[name] = int(mm.group(1)) / 100.0
                break
print("T2 health loss (HP):", t2)
MUL = (1 + 99 * 0.025) * (1 + 9 * 0.0202)
EXP = {"W1S1": 46, "W1S4": 94, "W1S5": 112, "W1S7": 167, "W1S10": 268.5,
       "W7S10": 217.5, "W13S10": 72, "W4S10": 270, "W2S1": 46, "W8S9": 189.5,
       "W9S10": 242, "W11S5": 119, "W14S10": 86, "W15S10": 64}
for name, base in EXP.items():
    obs = t2.get(name)
    print(f"  {name}: base_max={base:g} expect≈{base * MUL:.1f} observed={obs}")

# T2 效果 NBT 摘要（1.20.1 NBT 为数字 Id）
EFF_NAME = {1: "speed", 2: "slowness", 3: "haste", 4: "mining_fatigue", 5: "strength",
            6: "instant_health", 7: "instant_damage", 8: "jump_boost", 9: "nausea", 10: "regeneration",
            11: "resistance", 12: "fire_resistance", 13: "water_breathing", 14: "invisibility",
            15: "blindness", 16: "night_vision", 17: "hunger", 18: "weakness", 19: "poison",
            20: "wither", 21: "health_boost", 22: "absorption", 23: "saturation", 24: "glowing",
            25: "levitation", 28: "slow_falling"}
for i, l in enumerate(lines):
    m = re.search(r"@@MARK T2_EFF(BOT|COW)_([A-Z0-9]+)", l)
    if not m:
        continue
    for j in range(i + 1, min(i + 5, len(lines))):
        if "has the following entity data" in lines[j]:
            nbt = lines[j].split("has the following entity data:", 1)[-1]
            found = []
            for blk in re.findall(r"\{[^{}]*\}", nbt):
                mi = re.search(r"Id:\s*(\d+)", blk)
                ma = re.search(r"Amplifier:\s*(\d+)b", blk)
                md = re.search(r"Duration:\s*(-?\d+)", blk)
                if mi:
                    eid = int(mi.group(1))
                    found.append((EFF_NAME.get(eid, str(eid)), int(ma.group(1)) + 1 if ma else 0,
                                  int(md.group(1)) if md else -999))
            print(f"T2_EFF {m.group(2)} {m.group(1)}:", found[:14])
            break
        if "Found no elements" in lines[j]:
            print(f"T2_EFF {m.group(2)} {m.group(1)}: []")
            break

# T3
for i, l in enumerate(lines):
    for tag, pat in (("T3_REMAIN_FX", r"#fx has (-?\d+) \[dl_probe\]"), ("T3_REMAIN_BREAK_MARKERS", r"#mk has (-?\d+) \[dl_probe\]")):
        if f"@@MARK {tag}" in l:
            for j in range(i + 1, min(i + 4, len(lines))):
                mm = re.search(pat, lines[j])
                if mm:
                    print(tag, mm.group(1))
                    break

# 错误扫描
pats = ["Failed to load function", "Couldn't parse", "Unknown or incomplete command", "Invalid command",
        "Failed to execute", "Mixin apply error", "InvalidMixinException", "MixinTransformerError", "Exception"]
for pat in pats:
    hits = [x for x in lines if pat in x]
    print(f"ERR {pat}: {len(hits)}", hits[:2])

print("\n===== LOG ERRORS =====")
for l in lines:
    if any(k in l for k in pats + ["ERROR", "Test failed"]):
        print(l[:260])
print("total lines:", len(lines))