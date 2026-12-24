# -*- coding: utf-8 -*-
import subprocess, threading, time, re, shutil
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v35_coords5.log"
PTS = [
    ("A_tavern", "minecraft:overworld", 1137, 88, -3006),
    ("B_chief", "minecraft:overworld", -1824, 66, 541),
    ("C_courier", "minecraft:overworld", -1819, 66, 540),
    ("D_watchman", "minecraft:overworld", -2085, 68, 253),
    ("E_teller", "minecraft:overworld", -487, 70, 377),
    ("F_gate", "minecraft:overworld", -491, 68, 667),
    ("G_herb", "minecraft:overworld", 715, 67, -54),
    ("H_lake", "minecraft:overworld", 1964, 71, 426),
    ("I_captain", "minecraft:overworld", 1353, 72, -1680),
    ("J_apoth", "minecraft:overworld", 598, 84, -1694),
    ("K_arch", "minecraft:overworld", 3572, 72, 1046),
    ("L_pope", "minecraft:overworld", 3587, 101, 896),
    ("M_lamp", "minecraft:overworld", -3844, 118, 227),
    ("N_ice", "minecraft:overworld", 2204, 92, -3198),
    ("O_spy", "douluo:slaughter_city", -246, 40, 257),
]
dp = SRV / "world" / "datapacks" / "v35probe"
if dp.exists(): shutil.rmtree(dp)
(dp / "data" / "probe" / "functions").mkdir(parents=True)
(dp / "pack.mcmeta").write_text('{"pack":{"pack_format":15,"description":"v35probe"}}', encoding="utf-8")
f1 = ["say START1"]
f2 = ["say START2"]
for k, dim, x, y, z in PTS:
    f1.append(f"execute in {dim} positioned {x} {y} {z} run forceload add ~ ~")
    f2.append(f"execute in {dim} if block {x} {y} {z} minecraft:air run say {k}_FEET_AIR")
    f2.append(f"execute in {dim} unless block {x} {y} {z} minecraft:air run say {k}_FEET_NOT_AIR")
    f2.append(f"execute in {dim} if block {x} {y+1} {z} minecraft:air run say {k}_HEAD_AIR")
    f2.append(f"execute in {dim} if block {x} {y-1} {z} minecraft:air run say {k}_BELOW_AIR")
    f2.append(f"execute in {dim} if block {x} {y-1} {z} minecraft:water run say {k}_BELOW_WATER")
    f2.append(f"execute in {dim} if block {x} {y-1} {z} minecraft:lava run say {k}_BELOW_LAVA")
    f2.append(f"execute in {dim} if block {x} {y-1} {z} #minecraft:mineable/shovel run say {k}_BELOW_SHOVEL")
    f2.append(f"execute in {dim} if block {x} {y-1} {z} #minecraft:mineable/pickaxe run say {k}_BELOW_PICK")
f2.append("say DONE2")
(dp / "data" / "probe" / "functions" / "load1.mcfunction").write_text("\n".join(f1) + "\n", encoding="utf-8")
(dp / "data" / "probe" / "functions" / "check2.mcfunction").write_text("\n".join(f2) + "\n", encoding="utf-8")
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
time.sleep(3)
def send(c, w=0.3):
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
send("reload", 1.5)
send("function probe:load1", 1.5)
send("function probe:check2", 2.0)
send("stop", 1)
try: p.wait(timeout=90)
except Exception: p.kill()
txt = "\n".join(lines)
seg = txt.split("START2", 1)[-1].split("DONE2", 1)[0] if "START2" in txt else txt[-3000:]
for l in seg.splitlines():
    m = re.search(r"\[Server\] (\w+_(?:FEET|HEAD|BELOW)\w*)", l)
    if m: print(m.group(1))
print("ERRS", sum(1 for l in seg.splitlines() if "Unknown or incomplete" in l))
try: shutil.rmtree(dp)
except Exception: pass