# -*- coding: utf-8 -*-
"""v30 探针（主世界高空石台，假人 Tester）：
  G1 首次 trigger 31 → dl_wuhun_on 出现、武魂模型生成
  G2 再次 trigger 31 → dl_wuhun_on 消失、dl_wuhun_toggling 不残留、模型清除（修复 G 键收不回）
  G3/G4 重复一次确认可反复开关
  M1 魂力清零后 2 秒 → dl_mana ≈ 4（每 10 tick +1 = 0.5 秒 1 点，旧版为 2）
  D1 普通修炼 → 修为 +3；D2 玄天功 → 修为 +15
  C1 释放第 1 魂技 → dl_cd_skill1 被设置（函数正常执行、无报错）
"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v30.log"
P = "Tester"

p = subprocess.Popen([JAVA, "-Ddouluo.boss.debug=true", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - t0, 1), flush=True)
time.sleep(6.0)

def send(cmd, wait=0.2):
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

def say(tag, w=0.08): send("say @@MARK " + tag, w)

def state(tag):
    say(tag)
    send(f"execute as {P} run data get entity @s Tags", 0.30)
    send("scoreboard players set #c dl_probe -1", 0.06)
    send(f"execute in minecraft:overworld positioned 105.5 150 105.5 store result score #c dl_probe if entity @e[type=minecraft:item_display,tag=dl_wuhun_model,distance=..12]", 0.12)
    send("scoreboard players get #c dl_probe", 0.25)

def get(tag, target, obj):
    say(tag)
    send(f"scoreboard players get {target} {obj}", 0.28)

send("say @@V30_START", 0.4)
send("gamerule doMobSpawning false", 0.2)
send("gamerule sendCommandFeedback true", 0.1)
send("scoreboard objectives add dl_probe dummy", 0.2)
send(f"player {P} kill", 0.2)
send("execute in minecraft:overworld run forceload add 96 96 112 112", 1.5)
send("execute in minecraft:overworld run fill 98 149 98 112 149 112 minecraft:stone", 0.4)
send("execute in minecraft:overworld run fill 98 150 98 112 156 112 minecraft:air", 0.3)
send("execute in minecraft:overworld positioned 105.5 150 105.5 run player " + P + " spawn", 2.5)
send(f"gamemode survival {P}", 0.2)
send(f"execute in minecraft:overworld run tp {P} 105.5 150 105.5 180 0", 0.4)
for cmd in [f"scoreboard players set {P} dl_power 300", f"scoreboard players set {P} dl_cap 300",
            f"scoreboard players set {P} dl_awakened 1", f"scoreboard players set {P} dl_wuhun 6",
            f"scoreboard players set {P} dl_joined 1", f"scoreboard players set {P} dl_trigger 0",
            f"scoreboard players set {P} dl_rings 1", f"scoreboard players set {P} dl_ring1 3",
            f"scoreboard players set {P} dl_ringyr1 1000", f"scoreboard players set {P} dl_ringsp1 7",
            f"scoreboard players set {P} dl_exp 0", f"scoreboard players set {P} dl_exp_need 6",
            f"scoreboard players set {P} dl_mana_regen 0"]:
    send(cmd, 0.05)
time.sleep(1.5)
state("G0_INITIAL")

send(f"execute as {P} at @s run trigger dl_trigger set 31", 0.5)
time.sleep(1.5)
state("G1_AFTER_FIRST_TRIGGER")

send(f"execute as {P} at @s run trigger dl_trigger set 31", 0.5)
time.sleep(1.5)
state("G2_AFTER_SECOND_TRIGGER")

send(f"execute as {P} at @s run trigger dl_trigger set 31", 0.5)
time.sleep(1.5)
state("G3_AFTER_THIRD_TRIGGER")

send(f"execute as {P} at @s run trigger dl_trigger set 31", 0.5)
time.sleep(1.5)
state("G4_AFTER_FOURTH_TRIGGER")

# M1：魂力恢复速度（2 秒 = 40 tick → 4 点；旧 20 tick/点 只有 2 点）
send(f"execute as {P} run scoreboard players set @s dl_mana 0", 0.1)
send(f"execute as {P} run scoreboard players set @s dl_mana_regen 0", 0.1)
time.sleep(2.0)
get("M1_MANA_AFTER_2S", P, "dl_mana")
get("M1_MANA_MAX", P, "dl_mana_max")

# D1：普通修炼 +3
send(f"scoreboard players set {P} dl_power 1", 0.06)
send(f"scoreboard players set {P} dl_cap 10", 0.06)
send(f"scoreboard players set {P} dl_exp 0", 0.06)
send(f"scoreboard players set {P} dl_exp_need 6", 0.06)
send(f"scoreboard players set {P} dl_cd_meditate 0", 0.06)
send(f"tag {P} remove dl_xuantian", 0.06)
send(f"execute as {P} at @s run function douluo:gameplay/meditate/do", 0.4)
get("D1_EXP_AFTER_NORMAL_MEDITATE", P, "dl_exp")

# D2：玄天功 +15
send(f"scoreboard players set {P} dl_power 1", 0.06)
send(f"scoreboard players set {P} dl_cap 10", 0.06)
send(f"scoreboard players set {P} dl_exp 0", 0.06)
send(f"scoreboard players set {P} dl_exp_need 6", 0.06)
send(f"scoreboard players set {P} dl_cd_meditate 0", 0.06)
send(f"tag {P} add dl_xuantian", 0.06)
send(f"execute as {P} at @s run function douluo:gameplay/meditate/do", 0.5)
get("D2_EXP_AFTER_XUANTIAN_MEDITATE", P, "dl_exp")
send(f"tag {P} remove dl_xuantian", 0.06)

# C1：第 1 魂技正常施放
send(f"scoreboard players set {P} dl_power 300", 0.06)
send(f"scoreboard players set {P} dl_cap 300", 0.06)
send(f"scoreboard players set {P} dl_rings 1", 0.06)
send(f"scoreboard players set {P} dl_ring1 3", 0.06)
send(f"scoreboard players set {P} dl_ringyr1 1000", 0.06)
send(f"scoreboard players set {P} dl_ringsp1 7", 0.06)
send(f"scoreboard players set {P} dl_mana 500", 0.06)
send(f"scoreboard players set {P} dl_mana_max 620", 0.06)
send(f"scoreboard players set {P} dl_cd_skill1 0", 0.06)
send(f"execute as {P} at @s run function douluo:gameplay/skills/cast_1", 0.6)
get("C1_CD_SKILL1", P, "dl_cd_skill1")
get("C1_MANA_AFTER_CAST", P, "dl_mana")

time.sleep(0.8)
send(f"player {P} kill", 0.2)
send("execute in minecraft:overworld run forceload remove all", 0.2)
send("stop", 1.0)
time.sleep(2.0)
try: p.wait(timeout=15)
except Exception: p.kill()

log = LOG.read_text(encoding="utf-8", errors="replace")
print("\n===== v30 SUMMARY =====")
for tag in ["G0_INITIAL", "G1_AFTER_FIRST_TRIGGER", "G2_AFTER_SECOND_TRIGGER", "G3_AFTER_THIRD_TRIGGER", "G4_AFTER_FOURTH_TRIGGER"]:
    i = log.rfind("@@MARK " + tag)
    if i < 0:
        print(tag, "-> MISSING"); continue
    seg = log[i:i + 1600].split("\n")[1:6]
    vals = [x.split("]: ", 1)[-1].strip() for x in seg if ("has " in x or "No entity" in x or "failed" in x)]
    print(tag, "->", " | ".join(vals[:2]))
for tag in ["M1_MANA_AFTER_2S", "M1_MANA_MAX", "D1_EXP_AFTER_NORMAL_MEDITATE", "D2_EXP_AFTER_XUANTIAN_MEDITATE",
            "C1_CD_SKILL1", "C1_MANA_AFTER_CAST"]:
    i = log.rfind("@@MARK " + tag)
    if i < 0:
        print(tag, "-> MISSING"); continue
    seg = log[i:i + 900].split("\n")[1:4]
    vals = [x.split("]: ", 1)[-1].strip() for x in seg if ("has " in x or "Test failed" in x or "No entity" in x)]
    print(tag, "->", " | ".join(vals[:2]))
for pat in ["盘膝修炼：修为 +", "玄天功运转：修为 +", "武魂已收回", "Failed to load function", "Unknown function", "ERROR", "Exception"]:
    hits = [l for l in log.split("\n") if pat in l]
    print("LOG", pat, "hits:", len(hits), ("| " + hits[0][:140]) if hits else "")