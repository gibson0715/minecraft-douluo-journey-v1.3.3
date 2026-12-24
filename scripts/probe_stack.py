# -*- coding: utf-8 -*-
"""在首次传送进入唐门卡顿瞬间抓 Server thread 堆栈，定位 3~4 秒卡顿根因"""
import subprocess, threading, time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
JSTACK = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\jstack.exe"
lines = []
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.3)
time.sleep(12)

def send(cmd, wait=0.3):
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

send("player v131bot spawn", 1.0)
time.sleep(1.5)
for cmd in ["scoreboard players set v131bot dl_awakened 1", "scoreboard players set v131bot dl_power 99",
            "scoreboard players set v131bot dl_rings 9", "scoreboard players set v131bot dl_wuhun 1",
            "gamemode survival v131bot", "effect give v131bot minecraft:resistance 9999 4"]:
    send(cmd, 0.15)
time.sleep(1.0)

# 触发传送，立即采样 Server thread 堆栈
p.stdin.write("execute in douluo:tangmen_realm as v131bot run tp @s 0.5 -16 24.5 180 0\n")
p.stdin.flush()
time.sleep(0.8)
for i in range(4):
    try:
        out = subprocess.run([JSTACK, str(p.pid)], capture_output=True, text=True, timeout=15).stdout
    except Exception as e:
        print("jstack fail", e); break
    # extract Server thread block
    idx = out.find('"Server thread"')
    block = out[idx:idx + 3000] if idx >= 0 else "NO SERVER THREAD"
    print(f"===== jstack #{i} =====")
    print("\n".join(block.splitlines()[:35]))
    time.sleep(0.6)
print("===== log tail =====")
for l in lines[-25:]:
    if "Can't keep" in l or "Teleported" in l or "joined" in l:
        print(l)
send("stop", 0.5)
try: p.wait(timeout=20)
except Exception: p.kill()