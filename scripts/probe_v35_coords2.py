# -*- coding: utf-8 -*-
import subprocess, threading, time, re
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v35_coords2.log"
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
def send(c, w=0.15):
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
send("forceload add -1824 -3006 3587 1046", 2.0)
for y in (63, 64, 65, 66, 67):
    for dx in (-2, 0, 1):
        send(f"execute positioned {-1822+dx} {y} 542 if block ~ ~ ~ minecraft:air run say A1_{y}_{dx}_AIR")
        send(f"execute positioned {-1822+dx} {y} 542 unless block ~ ~ ~ minecraft:air run say A1_{y}_{dx}_SOLID")
for y in (86, 87, 88, 89):
    send(f"execute positioned 1137 {y} -3006 if block ~ ~ ~ minecraft:air run say A2_{y}_AIR")
    send(f"execute positioned 1137 {y} -3006 unless block ~ ~ ~ minecraft:air run say A2_{y}_SOLID")
send("forceload remove -1824 -3006 3587 1046", 0.3)
send("stop", 1)
try: p.wait(timeout=90)
except Exception: p.kill()
txt = "\n".join(lines)
for l in txt.splitlines():
    m = re.search(r"(A1_\w+|A2_\w+)", l)
    if m and "say" not in l: print(m.group(0))
print("ERRORS:", [l for l in txt.splitlines() if "Unknown or incomplete" in l][:5])