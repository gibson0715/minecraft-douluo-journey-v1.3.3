# -*- coding: utf-8 -*-
"""V1.3.0 器武魂快速路径回归：开启后主手替换为武魂武器，关闭后原物品原样归还且不丢不复制。"""
import subprocess, threading, time, re
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []; failures = []
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)


def rd():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))


threading.Thread(target=rd, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
time.sleep(3)


def send(c, w=0.45):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
    return lines[i:]


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (" | " + str(detail) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


send("player v1304wu spawn", 1.4); time.sleep(1)
send("gamemode survival v1304wu", 0.3)
send("clear v1304wu", 0.3)
send("item replace entity v1304wu weapon.mainhand with minecraft:diamond_sword 1", 0.3)
send("scoreboard players set v1304wu dl_awakened 1", 0.2)
send("scoreboard players set v1304wu dl_wuhun 1", 0.2)
send("scoreboard players set v1304wu dl_power 20", 0.2)
send("tag v1304wu add dl_wuhun_on", 0.2)
send("tag v1304wu add dl_weapon_on", 0.2)
send("tag v1304wu add dl_weapon_w1", 0.3)
time.sleep(0.8)
out = " ".join(send("data get entity v1304wu Inventory", 0.5))
check("weapon_replaced", "dl_wuhun_weapon: 1" in out and "diamond_sword" not in out, out[-160:])
# 连续多个 tick 走快速路径，武器仍正确
time.sleep(0.8)
out2 = " ".join(send("data get entity v1304wu Inventory", 0.5))
check("fast_path_keeps_weapon", "dl_wuhun_weapon: 1" in out2 and "diamond_sword" not in out2, out2[-160:])
# 关闭武魂：应立刻归还原物
send("tag v1304wu remove dl_wuhun_on", 0.2)
send("tag v1304wu remove dl_weapon_on", 0.2)
send("tag v1304wu remove dl_weapon_w1", 0.3)
time.sleep(0.8)
out3 = " ".join(send("data get entity v1304wu Inventory", 0.5))
check("restore_original", "diamond_sword" in out3 and "dl_wuhun_weapon" not in out3, out3[-160:])
# 再次开启 + 关闭，不复制不丢失
send("tag v1304wu add dl_wuhun_on", 0.15)
send("tag v1304wu add dl_weapon_on", 0.15)
send("tag v1304wu add dl_weapon_w1", 0.35)
time.sleep(0.6)
out4 = " ".join(send("data get entity v1304wu Inventory", 0.5))
check("reopen_replaces", "dl_wuhun_weapon: 1" in out4 and "diamond_sword" not in out4, out4[-160:])
send("tag v1304wu remove dl_wuhun_on", 0.15)
send("tag v1304wu remove dl_weapon_on", 0.15)
send("tag v1304wu remove dl_weapon_w1", 0.3)
time.sleep(0.8)
out5 = " ".join(send("data get entity v1304wu Inventory", 0.5))
check("close_again_single_sword", out5.count("diamond_sword") == 1 and "dl_wuhun_weapon" not in out5, out5[-160:])
send("player v1304wu kill", 0.4)
send("stop", 0.8)
try:
    p.wait(timeout=20)
except Exception:
    p.kill()
print("\nRESULT:", "ALL PASS" if not failures else f"FAIL {failures}", flush=True)
raise SystemExit(0 if not failures else 1)