# -*- coding: utf-8 -*-
import subprocess, threading, time, re
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v35_coords3.log"
PTS = [
    ("tavern_bloody", "minecraft:overworld", 1137, 88, -3006),
    ("shenghun_chief", "minecraft:overworld", -1824, 66, 541),
    ("shenghun_courier", "minecraft:overworld", -1819, 66, 540),
    ("nuoding_watchman", "minecraft:overworld", -2085, 68, 253),
    ("suotuo_storyteller", "minecraft:overworld", -487, 70, 377),
    ("shrek_gatekeeper", "minecraft:overworld", -491, 68, 667),
    ("xingdou_herbalist", "minecraft:overworld", 715, 67, -54),
    ("lake_warden", "minecraft:overworld", 1964, 71, 426),
    ("tiandou_captain", "minecraft:overworld", 1353, 72, -1680),
    ("qibao_apothecary", "minecraft:overworld", 598, 84, -1694),
    ("wuhun_archivist", "minecraft:overworld", 3572, 72, 1046),
    ("pope_servant", "minecraft:overworld", 3587, 101, 896),
    ("haishen_lampkeeper", "minecraft:overworld", -3844, 118, 227),
    ("ice_scout", "minecraft:overworld", 2204, 92, -3198),
    ("shalu_spy", "douluo:slaughter_city", -246, 40, 257),
]
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
time.sleep(4)
def send(c, w=0.12):
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
send("forceload remove all", 0.3)
for k, dim, x, y, z in PTS:
    send(f"forceload add {x} {z}", 0.15)
time.sleep(5)
send("say STARTV35", 0.3)
for i, (k, dim, x, y, z) in enumerate(PTS, 1):
    tag = f"P{i}"
    send(f"execute in {dim} positioned {x} {y} {z} run say T{tag}", 0.1)
    send(f"execute in {dim} positioned {x} {y} {z} if block ~ ~-1 ~ minecraft:air run say B{tag}", 0.1)
    send(f"execute in {dim} positioned {x} {y} {z} if block ~ ~-1 ~ minecraft:water run say W{tag}", 0.1)
    send(f"execute in {dim} positioned {x} {y} {z} if block ~ ~-1 ~ minecraft:lava run say L{tag}", 0.1)
    send(f"execute in {dim} positioned {x} {y} {z} unless block ~ ~ ~ minecraft:air run say F{tag}", 0.1)
    send(f"execute in {dim} positioned {x} {y} {z} unless block ~ ~1 ~ minecraft:air run say H{tag}", 0.1)
send("say ENDV35", 0.3)
send("forceload remove all", 0.2)
send("stop", 1)
try: p.wait(timeout=90)
except Exception: p.kill()
txt = "\n".join(lines)
seg = txt.split("STARTV35", 1)[-1].split("ENDV35", 1)[0]
for l in seg.splitlines():
    m = re.search(r"\[Server\] ([TBWLFH])(P\d+)", l)
    if m: print(m.group(0), dict((f"P{i}", pt[0]) for i, pt in enumerate(PTS, 1))[m.group(2)])
print("ERRS", sum(1 for l in seg.splitlines() if "Unknown or incomplete" in l))