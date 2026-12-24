# -*- coding: utf-8 -*-
"""v29b 探针（主世界高空石台，假人 Tester）：回归魂环吸收补丁 + Boss 奖励环
  T1 1200 年人面魔蛛 → dl_rings=1 / dl_ring1=3 / dl_ringyr1=1200 / dl_ringsp1=2
  T2 第1环 50000 年越级 → 拒绝并原样退回（item dl_year=50000）
  T3 泰坦巨猿 reward → 2105 十万年魂环（year=110000 sp=17）
  T4 天青牛蟒 reward → 2105 十万年魂环（year=110000 sp=18）
  T5 第7环 150000 年（7 环起不限）→ 允许
  T6 第1环 9999 年边界 → 允许
"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v29b.log"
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

def send(cmd, wait=0.25):
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

def say(tag, w=0.1): send("say @@MARK " + tag, w)

def score(tag, target, obj):
    say(tag); send(f"scoreboard players get {target} {obj}", 0.32)

def count(tag, selector):
    say(tag)
    send("scoreboard players set #c dl_probe -1", 0.08)
    send(f"execute in minecraft:overworld positioned 105.5 150 105.5 store result score #c dl_probe if entity {selector}", 0.15)
    send("scoreboard players get #c dl_probe", 0.35)

def get(tag, target, path):
    say(tag); send(f"execute in minecraft:overworld positioned 105.5 150 105.5 run data get entity {target} {path}", 0.35)

send("say @@V29B_START", 0.4)
send("gamerule doMobSpawning false", 0.2)
send("scoreboard objectives add dl_probe dummy", 0.2)
send(f"player {P} kill", 0.2)
send("execute in minecraft:overworld run forceload add 96 96 112 112", 2.0)
send("execute in minecraft:overworld run fill 98 149 98 112 149 112 minecraft:stone", 0.5)
send("execute in minecraft:overworld run fill 98 150 98 112 156 112 minecraft:air", 0.4)
send("execute in minecraft:overworld positioned 105.5 150 105.5 run player " + P + " spawn", 2.5)
send(f"gamemode survival {P}", 0.25)
send(f"execute in minecraft:overworld run tp {P} 105.5 150 105.5 180 0", 0.5)
send(f"scoreboard players set {P} dl_power 300", 0.12)
send(f"scoreboard players set {P} dl_awakened 1", 0.12)
send(f"scoreboard players set {P} dl_wuhun 6", 0.12)
send(f"scoreboard players set {P} dl_joined 1", 0.12)
say("DBG_POS")
send(f"execute as {P} at @s run data get entity @s Pos", 0.4)

def reset_rings(n=0):
    send(f"scoreboard players set {P} dl_rings {n}", 0.1)
    for i in range(1, 10):
        tier = 5 if i >= 5 else i
        yr = 100000 if i >= 5 else i * 100
        sp = 17 if i >= 5 else i
        send(f"scoreboard players set {P} dl_ring{i} {tier if i <= n else 0}", 0.04)
        send(f"scoreboard players set {P} dl_ringyr{i} {yr if i <= n else 0}", 0.04)
        send(f"scoreboard players set {P} dl_ringsp{i} {sp if i <= n else 0}", 0.04)

def summon_ring(cmd, year, sp):
    send("execute in minecraft:overworld run kill @e[type=minecraft:snowball]", 0.12)
    send("execute in minecraft:overworld run kill @e[type=minecraft:item]", 0.12)
    send(f'execute in minecraft:overworld run summon minecraft:snowball 105.5 152 102.5 '
         f'{{Item:{{id:"minecraft:snowball",Count:1b,tag:{{CustomModelData:{cmd},dl_year:{year},dl_sp:{sp}}}}}}}', 0.18)
    send(f"execute as {P} at @s run function douluo:gameplay/items/right_click", 0.7)

# T1
reset_rings(0); summon_ring(2103, 1200, 2)
score("T1_RINGS", P, "dl_rings"); score("T1_TIER", P, "dl_ring1")
score("T1_YEAR", P, "dl_ringyr1"); score("T1_SP", P, "dl_ringsp1")
count("T1_SNOWBALL_LEFT", "@e[type=minecraft:snowball]")

# T2
reset_rings(0); summon_ring(2104, 50000, 2)
score("T2_RINGS", P, "dl_rings")
send("scoreboard players set #c dl_probe -1", 0.08)
send(f"execute as {P} store result score #c dl_probe run clear {P} minecraft:snowball{{CustomModelData:2104,dl_year:50000,dl_sp:2}} 1", 0.25)
say("T2_RETURNED_RING_IN_BAG"); send("scoreboard players get #c dl_probe", 0.35)

# T3 / T4
send(f"execute as {P} run clear {P}", 0.15)
send(f"execute as {P} run function douluo:gameplay/boss/reward_titan_ape", 0.7)
send("scoreboard players set #c dl_probe -1", 0.08)
send(f"execute as {P} store result score #c dl_probe run clear {P} minecraft:snowball{{CustomModelData:2105,dl_year:110000,dl_sp:17}} 1", 0.2)
say("T3_TITAN_RING_MATCH"); send("scoreboard players get #c dl_probe", 0.35)
send(f"execute as {P} run clear {P}", 0.15)
send(f"execute as {P} run function douluo:gameplay/boss/reward_azure_bull_python", 0.7)
send("scoreboard players set #c dl_probe -1", 0.08)
send(f"execute as {P} store result score #c dl_probe run clear {P} minecraft:snowball{{CustomModelData:2105,dl_year:110000,dl_sp:18}} 1", 0.2)
say("T4_AZURE_RING_MATCH"); send("scoreboard players get #c dl_probe", 0.35)

# T5
reset_rings(6); summon_ring(2105, 150000, 17)
score("T5_RINGS", P, "dl_rings"); score("T5_YEAR7", P, "dl_ringyr7"); score("T5_SP7", P, "dl_ringsp7")

# T6
reset_rings(0); summon_ring(2103, 9999, 2)
score("T6_RINGS", P, "dl_rings"); score("T6_YEAR1", P, "dl_ringyr1")

time.sleep(0.8)
send("stop", 1.0)
time.sleep(2.0)
try: p.wait(timeout=15)
except Exception: p.kill()

log = LOG.read_text(encoding="utf-8", errors="replace")
print("\n===== v29b SUMMARY =====")
for tag in ["DBG_POS", "T1_RINGS", "T1_TIER", "T1_YEAR", "T1_SP", "T1_SNOWBALL_LEFT", "T2_RINGS",
            "T2_RETURNED_RING_IN_BAG", "T3_TITAN_RING_MATCH", "T4_AZURE_RING_MATCH",
            "T5_RINGS", "T5_YEAR7", "T5_SP7", "T6_RINGS", "T6_YEAR1"]:
    i = log.rfind("@@MARK " + tag)
    if i < 0:
        print(tag, "-> MISSING"); continue
    seg = log[i:i + 1500].split("\n")[1:4]
    vals = [x.split("]: ", 1)[-1].strip() for x in seg if ("has " in x or "Test failed" in x or "No entity" in x or "has the following" in x)]
    print(tag, "->", " | ".join(vals[:2]))
for pat in ["mixin errors", "Failed to load function", "ERROR", "Exception", "fell from"]:
    print(pat, "hits:", len([l for l in log.split("\n") if pat.lower() in l.lower()]))
