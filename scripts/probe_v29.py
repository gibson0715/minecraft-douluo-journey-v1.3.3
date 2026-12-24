# -*- coding: utf-8 -*-
"""v29 探针（服务端 + Carpet 假人 Bot）
  T1 解锁门槛：8 环时 cast_10 被拒绝（cd10=0）；补到 9 环后放行（cd10>0）
  T2 16 武魂 × 第 5~10 槽 = 96 个魂技全量施放：trigger dl_trigger set 45..50 → dl_cd_skillN 置位 + dl_skill6_fx 特效实体生成
  T3 特效寿命：等待 12 秒后 dl_skill6_fx / dl_break_cast 全部自动回收（0 残留）
  T4 方块破坏（主世界）：昊天锤 第 5 槽（半径 5.6/深 3）与第 10 槽神技（半径 8.8/深 5）在石质平台上留下对应弹坑
  T5 旧 1~4 槽回归：六翼天使第 4 魂技仍走旧 3D 特效引擎（dl_mod_fx）
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v29.log"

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


def send(cmd, wait=0.1):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def say(tag, wait=0.05):
    send("say @@MARK " + tag, wait)


send("say @@V29_START", 0.2)
send("gamerule doMobSpawning false", 0.15)
send("gamerule doMobLoot false", 0.15)
send("scoreboard objectives add dl_probe dummy", 0.15)
send("player Bot kill", 0.2)
send("execute in douluo:boss_arena run forceload add -24 -24 24 24", 1.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 0.5)
# 空中屏障平台（isNaturalTerrain=false，不会被魂技破坏），避免测试施放时掉进弹坑或打坏原有地形
send("execute in douluo:boss_arena run fill -20 150 -20 20 150 20 minecraft:barrier", 0.4)
send("execute in douluo:boss_arena run fill -20 151 -20 20 158 20 minecraft:air", 0.3)
send("execute in douluo:boss_arena positioned 0.5 151 5.5 run player Bot spawn", 1.6)
send("gamemode survival Bot", 0.2)
send("execute in douluo:boss_arena run tp Bot 0.5 151 5.5 180 0", 0.4)

SETUP = [
    ("dl_awakened", 1), ("dl_wuhun", 1), ("dl_power", 99), ("dl_cap", 99), ("dl_realm", 9),
    ("dl_joined", 1), ("dl_trigger", 0), ("dl_mana", 9999), ("dl_mana_max", 9999),
    ("dl_rings", 9), ("dl_ring_bonus", 300), ("dl_xtg", 1),
]
for k, v in SETUP:
    send(f"scoreboard players set Bot {k} {v}", 0.05)
for i in range(1, 10):
    send(f"scoreboard players set Bot dl_ring{i} 4", 0.03)
    send(f"scoreboard players set Bot dl_ringsp{i} 2", 0.03)
    yr = 800 if i <= 3 else (50000 if i <= 6 else 150000)
    send(f"scoreboard players set Bot dl_ringyr{i} {yr}", 0.03)
for s in range(1, 11):
    send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.03)
send("scoreboard players enable Bot dl_trigger", 0.15)
# 预热一枪（旧 1 槽），让登录/区块加载尖峰过去
send("execute as Bot run trigger dl_trigger set 41", 1.6)

# ---------------- T1 第 10 槽解锁门槛 ----------------
send("scoreboard players set Bot dl_rings 8", 0.15)
send("scoreboard players set Bot dl_cd_skill10 0", 0.12)
send("scoreboard players set Bot dl_mana 9999", 0.12)
send("execute as Bot run trigger dl_trigger set 50", 0.7)
say("T1_RINGS8_CD10")
send("scoreboard players get Bot dl_cd_skill10", 0.3)
send("scoreboard players set Bot dl_rings 9", 0.15)
send("scoreboard players set Bot dl_cd_skill10 0", 0.12)
send("scoreboard players set Bot dl_mana 9999", 0.12)
send("execute as Bot run trigger dl_trigger set 50", 0.7)
say("T1_RINGS9_CD10")
send("scoreboard players get Bot dl_cd_skill10", 0.3)
time.sleep(2.5)

# ---------------- T2 全量 96 魂技施放 ----------------
for w in range(1, 17):
    send(f"scoreboard players set Bot dl_wuhun {w}", 0.08)
    for s in range(5, 11):
        send(f"scoreboard players set Bot dl_cd_skill{s} 0", 0.06)
        send("scoreboard players set Bot dl_mana 9999", 0.06)
        send(f"execute as Bot run trigger dl_trigger set {40 + s}", 0.5)
        send("execute in douluo:boss_arena store result score #fx dl_probe if entity @e[tag=dl_skill6_fx]", 0.12)
        say(f"T2_{w}_{s}_CD")
        send(f"scoreboard players get Bot dl_cd_skill{s}", 0.15)
        say(f"T2_{w}_{s}_FX")
        send("scoreboard players get #fx dl_probe", 0.15)

# ---------------- T3 特效回收（最长 170tick=8.5s，+延迟） ----------------
say("T3_WAIT")
time.sleep(12.0)
send("execute in douluo:boss_arena store result score #fx dl_probe if entity @e[tag=dl_skill6_fx]", 0.2)
say("T3_REMAIN_FX")
send("scoreboard players get #fx dl_probe", 0.25)
send("execute in douluo:boss_arena store result score #mk dl_probe if entity @e[tag=dl_break_cast]", 0.2)
say("T3_REMAIN_BREAK_MARKERS")
send("scoreboard players get #mk dl_probe", 0.25)

# ---------------- T4 方块破坏（主世界，processBreakMarker 只处理主世界） ----------------
send("execute in minecraft:overworld run forceload add -24 -24 24 24", 1.5)


def ow_stone_platform():
    send("execute in minecraft:overworld run fill -20 66 -20 20 76 10 minecraft:air", 0.5)
    send("execute in minecraft:overworld run fill -18 70 -18 18 72 8 minecraft:stone", 0.5)


def ow_cleared(x, y, z, tag):
    say(tag)
    send(f"execute in minecraft:overworld if block {x} {y} {z} minecraft:air run say @@AIR {tag}", 0.15)
    send(f"execute in minecraft:overworld unless block {x} {y} {z} minecraft:air run say @@SOLID {tag}", 0.15)


# T4a 昊天锤 第 5 槽 震地波：前进 6 格落点 (0.5, 70..72, -3.5)，半径 5.6 深度 3
send("scoreboard players set Bot dl_wuhun 5", 0.15)
ow_stone_platform()
send("execute in minecraft:overworld run tp Bot 0.5 73 2.5 180 0", 0.6)
send("scoreboard players set Bot dl_cd_skill5 0", 0.12)
send("scoreboard players set Bot dl_mana 9999", 0.12)
say("T4A_PRE_Y71_X4")
send("execute in minecraft:overworld if block 4 71 -3 minecraft:stone run say @@SOLID_PRE", 0.2)
send("execute as Bot run trigger dl_trigger set 45", 0.2)
time.sleep(1.5)
ow_cleared(4, 71, -3, "T4A_Y71_X4")   # 距落点中心 (0,-4) √17 < 5.6 → 应被炸掉
ow_cleared(4, 70, -3, "T4A_Y70_X4")   # falloff≈0.68 → steps=floor(3*0.68+0.35)=2 → 70 层保留
ow_cleared(16, 72, 2, "T4A_FAR_CORNER")  # 远处石块应保留

# T4b 昊天锤 第 10 槽 一锤定乾坤：前进 11 格落点 (0.5, 70..72, -8.5)，半径 8.8 深度 5
ow_stone_platform()
send("execute in minecraft:overworld run tp Bot 0.5 73 2.5 180 0", 0.6)
send("scoreboard players set Bot dl_cd_skill10 0", 0.12)
send("scoreboard players set Bot dl_mana 9999", 0.12)
say("T4B_PRE")
send("execute in minecraft:overworld if block 0 71 -8 minecraft:stone run say @@SOLID_PRE", 0.2)
send("execute as Bot run trigger dl_trigger set 50", 0.2)
time.sleep(1.8)
ow_cleared(0, 72, -8, "T4B_Y72_CENTER")
ow_cleared(0, 70, -8, "T4B_Y70_CENTER")
ow_cleared(0, 69, -8, "T4B_Y69_CENTER")
ow_cleared(16, 72, 2, "T4B_FAR_CORNER")

# ---------------- T5 旧 1~4 槽回归（六翼天使第 4 魂技，旧特效引擎 dl_mod_fx） ----------------
ow_stone_platform()
send("execute in minecraft:overworld run tp Bot 0.5 73 2.5 180 0", 0.6)
send("scoreboard players set Bot dl_wuhun 6", 0.15)
send("scoreboard players set Bot dl_cd_skill4 0", 0.12)
send("scoreboard players set Bot dl_mana 9999", 0.12)
send("execute as Bot run trigger dl_trigger set 44", 0.6)
send("execute in minecraft:overworld store result score #old dl_probe if entity @e[tag=dl_mod_fx]", 0.2)
say("T5_OLD_FX")
send("scoreboard players get #old dl_probe", 0.2)
say("T5_CD4")
send("scoreboard players get Bot dl_cd_skill4", 0.25)

send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

text = "\n".join(lines)
print("\n===== MARKED LINES =====")
out = []
for l in lines:
    if any(k in l for k in ("@@MARK", "@@AIR", "@@SOLID", "@@SOLID_PRE", "Test failed",
                            "Failed to execute", "Unknown or incomplete", "Failed to load function",
                            "Couldn't parse", "Mixin apply error", "InvalidMixinException", "Exception")):
        out.append(l[:300])
for l in out[:40]:
    print(l)
print("... (tail)")
for l in out[-34:]:
    print(l)

print("\n===== KEY SUMMARY =====")
cd_vals = []
fx_vals = []
t1 = {}
for i, l in enumerate(lines):
    m = re.search(r"T1_(RINGS\d)_CD10", l)
    if m:
        for j in range(i + 1, min(i + 4, len(lines))):
            mm = re.search(r"Bot has (-?\d+) \[dl_cd_skill10\]", lines[j])
            if mm:
                t1[m.group(1)] = int(mm.group(1))
                break
    m = re.search(r"T2_(\d+)_(\d+)_(CD|FX)", l)
    if m:
        for j in range(i + 1, min(i + 5, len(lines))):
            if m.group(3) == "CD":
                mm = re.search(r"Bot has (-?\d+) \[dl_cd_skill\d+\]", lines[j])
            else:
                mm = re.search(r"#fx has (-?\d+) \[dl_probe\]", lines[j])
            if mm:
                (cd_vals if m.group(3) == "CD" else fx_vals).append((int(m.group(1)), int(m.group(2)), int(mm.group(1))))
                break
bad_cd = [(w, s, v) for w, s, v in cd_vals if v <= 0]
bad_fx = [(w, s, v) for w, s, v in fx_vals if v <= 0]
print("T1:", t1)
print("T2 casts parsed:", len(cd_vals), "cd_fail:", bad_cd[:12], "count", len(bad_cd))
print("T2 fx parsed:", len(fx_vals), "fx_zero:", bad_fx[:12], "count", len(bad_fx))
print("startup mixin errors:", len(re.findall(r"Mixin apply error|InvalidMixinException|MixinTransformerError", text)))
print("datapack load errors:", len(re.findall(r"Failed to load function|Couldn't parse", text)))
print("command failures:", len(re.findall(r"Unknown or incomplete command|Invalid command", text)))
print("exceptions in log:", len(re.findall(r"Exception", text)))