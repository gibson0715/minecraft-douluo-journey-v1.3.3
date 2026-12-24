# -*- coding: utf-8 -*-
"""jstack 采样：服务器在 cast_2 之后的 Server thread 在干什么。"""
import subprocess, threading, time, re, collections
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JDK = Path(r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin")
JAVA = str(JDK / "java.exe")
JSTACK = str(JDK / "jstack.exe")
LOG = SRV / "probe_jstack.log"

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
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
while time.time() - start < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("server started", round(time.time() - start, 1), "pid", p.pid, flush=True)


def send(cmd, wait=0.5):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


send("gamerule doMobSpawning false", 0.3)
send("execute in douluo:boss_arena run forceload add -64 -96 32 32", 2.5)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player]", 1.5)
send("execute in douluo:boss_arena positioned -25 26 -54 run player Bot spawn", 1.5)
for cmd in [
    "scoreboard players set Bot dl_awakened 1",
    "scoreboard players set Bot dl_wuhun 6",
    "scoreboard players set Bot dl_rings 9",
    "scoreboard players set Bot dl_power 99",
    "scoreboard players set Bot dl_cap 99",
    "scoreboard players set Bot dl_realm 9",
    "scoreboard players set Bot dl_mana 218",
    "scoreboard players set Bot dl_mana_max 218",
    "scoreboard players set Bot dl_joined 1",
    "scoreboard players set Bot dl_trigger 0",
    "scoreboard players set Bot dl_cd_skill2 0",
]:
    send(cmd, 0.15)
time.sleep(4.0)


def sample(tag):
    try:
        out = subprocess.run([JSTACK, str(p.pid)], capture_output=True, text=True, timeout=20,
                             encoding="utf-8", errors="replace").stdout
    except Exception as ex:
        print("jstack failed", ex)
        return
    blocks = out.split("\n\n")
    for b in blocks:
        if b.startswith('"Server thread"') or b.lstrip().startswith('"Server thread"'):
            frames = [l.strip() for l in b.splitlines() if l.strip().startswith("at ")]
            top = frames[:8]
            counts[tag][tuple(top[:6])] += 1
            if len(top) > 0:
                framecounter[tag][top[0]] += 1
                for f in frames[:20]:
                    allframes[tag][f] += 1
            return


counts = collections.defaultdict(collections.Counter)
framecounter = collections.defaultdict(collections.Counter)
allframes = collections.defaultdict(collections.Counter)

# 基线采样（空闲）
for i in range(8):
    sample("idle")
    time.sleep(1.0)

print(">>> CAST 2", flush=True)
send("execute as Bot at @s run function douluo:gameplay/skills/cast_2", 0.5)
t0 = time.time()
while time.time() - t0 < 45:
    sample("after_cast2")
    time.sleep(0.6)

print(">>> stop", flush=True)
try:
    send("stop", 0.5)
    p.wait(timeout=90)
except Exception:
    p.kill()

for tag in ["idle", "after_cast2"]:
    print("=====", tag, "samples:", sum(counts[tag].values()))
    for k, v in framecounter[tag].most_common(12):
        print(f"  {v:3d}  {k[:160]}")
    print("  -- top6 combos --")
    for k, v in counts[tag].most_common(4):
        print(f"  [{v}] " + " || ".join(x[:90] for x in k))
    print("  -- frames (any depth, top counts) --")
    for k, v in allframes[tag].most_common(14):
        print(f"  {v:3d}  {k[:150]}")
print("---- can't keep up lines ----")
for l in lines:
    if "Can't keep up" in l:
        print(l[:160])