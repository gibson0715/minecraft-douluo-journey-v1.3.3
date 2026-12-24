# -*- coding: utf-8 -*-
"""V1.3.0 热修验证：
1) 魂环生命档位改由 GrowthManager 持久修饰符提供（1~3 +4 / 4~6 +8 / 7~8 +12 / 9 +16）
2) passive_tick 不再给魂环玩家发 health_boost（不会每秒续时钳制血量）
3) 受伤后自然回血可稳定回满并停住，不再出现“回血→被压回”循环
4) 数据包 second_tick 无解析/执行错误，#v1304_slow 计数器按 5 秒周期运行
"""
import re
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = ROOT / "work_gameplay" / "probe_v1304_out.txt"
failures = []
lines = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
f = OUT.open("w", encoding="utf-8")


def reader():
    for l in p.stdout:
        s = l.rstrip("\n")
        lines.append(s)
        f.write(s + "\n")
        f.flush()


threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time() - t0, 1))
time.sleep(2.5)


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def last_num(ls, pattern):
    for l in reversed(ls):
        m = re.search(pattern, l)
        if m:
            return m.group(1)
    return None


def query_max_health(timeout=4.0):
    """发送属性查询并等待对应日志行，避免服务器短暂卡顿导致输出晚到而漏读。"""
    i = len(lines)
    p.stdin.write("attribute v1304bot minecraft:generic.max_health get\n")
    p.stdin.flush()
    t = time.time()
    pat = re.compile(r"Max Health for entity \S+ is ([0-9.]+)")
    while time.time() - t < timeout:
        time.sleep(0.15)
        for l in lines[i:]:
            m = pat.search(l)
            if m:
                return m.group(1), lines[i:]
    return None, lines[i:]


send("scoreboard objectives add dl_tick dummy", 0.3)
send("player v1304bot spawn", 1.5)
time.sleep(1.2)
# 清空成长 / 装备 / 临时效果，只留魂环档位；dl_power 保持 99，避免 fix_illegal_rings 把测试魂环回退
for sc in ["dl_awakened", "dl_wuhun", "dl_bone", "dl_rings"]:
    send(f"scoreboard players set v1304bot {sc} 0", 0.2)
send("scoreboard players set v1304bot dl_power 99", 0.2)
send("gamemode survival v1304bot", 0.3)
send("effect clear v1304bot minecraft:health_boost", 0.3)

# 1) 各档位最大生命（觉醒关：等级成长不生效，基础 20；dl_power 99 只用于放行魂环）
expected_tiers = [(1, 24.0), (3, 24.0), (4, 28.0), (6, 28.0), (7, 32.0), (8, 32.0), (9, 36.0)]
for ring, exp in expected_tiers:
    send(f"scoreboard players set v1304bot dl_rings {ring}", 0.2)
    time.sleep(1.1)
    val, out = query_max_health()
    ok = val is not None and abs(float(val) - exp) < 0.02
    check(f"ring_{ring}_max_health", ok, f"got={val} expected={exp}")

# 2) passive_tick 不再发 health_boost：等待 2.5 秒期间每秒检查
send("effect clear v1304bot minecraft:health_boost", 0.3)
hb_seen = False
for _ in range(3):
    time.sleep(1.0)
    out = send("data get entity v1304bot ActiveEffects", 0.3)
    if any("heal_the_boost" in l or "heal_the_boost" in l or "health_boost" in l for l in out):
        hb_seen = True
check("no_passive_health_boost", not hb_seen)

# 3) 9 环（觉醒关，最大 36）受伤后自然回血：应单调上涨并稳定停在 36.0
send("scoreboard players set v1304bot dl_rings 9", 0.3)
send("scoreboard players set v1304bot dl_power 99", 0.2)
time.sleep(0.6)
send("effect clear v1304bot minecraft:health_boost", 0.3)
out = send("damage v1304bot 24 minecraft:generic", 0.6)
print("damage out:", [l for l in out if "v1304bot" in l or "damage" in l][:3], flush=True)
if any("invulnerable" in l for l in out):
    out = send("data modify entity v1304bot Health set value 12.0f", 0.5)
    print("fallback set health:", [l for l in out if "v1304bot" in l][:3], flush=True)
samples = []
for i in range(45):
    time.sleep(1.0)
    out = send("data get entity v1304bot Health", 0.18)
    txt = " ".join(out)
    m = re.search(r"Health has the value ([0-9.]+)", txt)
    if not m:
        m = re.search(r"([0-9]+\.[0-9]+)[fFdD]?", txt)
    if m:
        samples.append(float(m.group(1)))
    if len(samples) >= 8 and abs(samples[-1] - 36.0) < 0.02 and abs(samples[-2] - 36.0) < 0.02 and abs(samples[-3] - 36.0) < 0.02:
        break
print("health samples:", samples, flush=True)
check("heal_reaches_full", len(samples) > 0 and abs(samples[-1] - 36.0) < 0.02, samples[-5:] if samples else None)
drops = [round(samples[i + 1] - samples[i], 2) for i in range(len(samples) - 1) if samples[i + 1] < samples[i] - 0.01]
check("no_health_oscillation", not drops, drops)
if len(samples) >= 5:
    check("heal_actually_rises", any(samples[i + 1] > samples[i] + 0.01 for i in range(len(samples) - 1)), samples[:8])

# 4) 满配：觉醒 1 + 魂力 99 + 9 环 -> 20 + 21.78 + 16 = 57.78
send("scoreboard players set v1304bot dl_awakened 1", 0.2)
send("scoreboard players set v1304bot dl_power 99", 0.2)
send("scoreboard players set v1304bot dl_rings 9", 0.2)
time.sleep(0.8)
val, _ = query_max_health()
check("max_health_power99_ring9", val is not None and abs(float(val) - 57.78) < 0.05, f"got={val} expected=57.78")

# 5) #v1304_slow 计数器应与世界 tick 同步每 5 秒循环到 1（采样两次）
out1 = send("scoreboard players get #v1304_slow dl_tick", 0.3)
vals = []
for _ in range(12):
    time.sleep(0.5)
    o = send("scoreboard players get #v1304_slow dl_tick", 0.2)
    for l in o:
        m = re.search(r"has\s+(-?\d+)|is\s+(-?\d+)", l)
        if m:
            vals.append(int(m.group(1) or m.group(2)))
check("slow_counter_cycles", 1 in vals and 6 not in vals and all(1 <= v <= 5 for v in vals), vals)

# 日志错误检查
errs = [l for l in lines if ("Failed to execute function" in l or "Couldn't load" in l or "Error:" in l
                             or "MinecraftException" in l or "Unknown or incomplete command" in l)
        and "UnsatisfiedLinkError" not in l and "required native library" not in l]
check("no_datapack_runtime_errors", not errs, errs[:5])
check("no_parsing_errors", not any("Failed to parse" in l or "Parsing error" in l for l in lines))

send("stop", 1.0)
try:
    p.wait(timeout=20)
except Exception:
    p.kill()
f.close()
print("\nRESULT:", "ALL PASS" if not failures else f"FAIL {failures}", flush=True)
raise SystemExit(0 if not failures else 1)