# -*- coding: utf-8 -*-
"""V1.3.4 飞行恢复探针：进入副本禁飞 → 按 L 退出(trigger 900) → 回主世界应恢复 mayfly=1b。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v134_flight_out.txt"
lines = []
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:300]) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-Ddouluo.ring.debug=true",
                      "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)


def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))


threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time() - t0, 1))
time.sleep(6.0)


def send(cmd, wait=0.3):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.4):
    return "\n".join(send(cmd, wait))


def set_score(who, obj, val):
    send(f"scoreboard players set {who} {obj} {val}", 0.08)


def abilities():
    s = out("data get entity mp1 abilities", 0.35)
    m = re.search(r"has the following entity data: (\{.*\})", s)
    return m.group(1) if m else s[-240:]


def dim():
    s = out("data get entity mp1 Dimension", 0.35)
    m = re.search(r'has the following entity data: "([^"]+)"', s)
    return m.group(1) if m else s[-200:]


try:
    send("gamerule sendCommandFeedback true", 0.15)
    send("scoreboard objectives add probe_obj dummy", 0.15)
    send("player mp1 spawn", 2.0)
    time.sleep(0.8)
    send("gamemode survival mp1", 0.4)
    send("effect clear mp1", 0.2)
    for obj, val in [("dl_awakened", 1), ("dl_power", 50), ("dl_rings", 1)]:
        set_score("mp1", obj, val)
    for t in ["dl_nofly", "dl_in_arena", "dl_sg_t1", "dl_tm_fight"]:
        send(f"tag mp1 remove {t}", 0.06)
    time.sleep(0.6)
    a0 = abilities()
    check("overworld_can_fly", re.search(r"mayfly:\s*1b", a0) is not None, a0)

    # 进入 Boss 战场
    send("tag mp1 add dl_in_arena", 0.1); send("execute in douluo:boss_arena as mp1 run tp @s 0.5 26 0.5 0 0", 0.8)
    time.sleep(1.0)
    a1 = abilities()
    check("boss_arena_dim", "boss_arena" in dim(), dim())
    check("boss_arena_no_fly", re.search(r"mayfly:\s*0b", a1) is not None, a1)

    # 按 L 退出（trigger 900），与 LeaveDungeonScreen 相同路径
    send("execute as mp1 run trigger dl_trigger set 900", 0.8)
    time.sleep(1.2)
    a2 = abilities()
    check("exit_boss_to_overworld", "overworld" in dim(), dim())
    check("exit_boss_restores_fly", re.search(r"mayfly:\s*1b", a2) is not None, a2)

    # 海神领域 → L 退出
    send("tag mp1 add dl_in_arena", 0.1); send("execute in douluo:boss_arena as mp1 run tp @s 0.5 26 0.5 0 0", 0.6)
    send("execute as mp1 in douluo:seagod_realm run tp @s 0 26 0", 0.8)
    time.sleep(1.0)
    a3 = abilities()
    check("seagod_dim", "seagod_realm" in dim(), dim())
    check("seagod_no_fly", re.search(r"mayfly:\s*0b", a3) is not None, a3)
    send("execute as mp1 run trigger dl_trigger set 900", 0.8)
    time.sleep(1.2)
    a4 = abilities()
    check("exit_seagod_to_overworld", "overworld" in dim(), dim())
    check("exit_seagod_restores_fly", re.search(r"mayfly:\s*1b", a4) is not None, a4)

    # 直接跨维度 tp（模拟其它返回路径）也应恢复
    send("execute as mp1 in douluo:seagod_realm run tp @s 0 26 0", 0.8)
    time.sleep(0.8)
    send("execute in minecraft:overworld run tp mp1 100 100 100", 0.8)
    time.sleep(1.2)
    a5 = abilities()
    check("direct_tp_restores_fly", re.search(r"mayfly:\s*1b", a5) is not None, a5)

    # 杀戮之都（不在禁飞列表）与唐门
    send("execute as mp1 in douluo:slaughter_city run tp @s 0 26 0", 0.8)
    time.sleep(0.8)
    send("execute as mp1 run trigger dl_trigger set 900", 0.8)
    time.sleep(1.0)
    a6 = abilities()
    check("exit_shalu_keeps_fly", re.search(r"mayfly:\s*1b", a6) is not None, a6)
finally:
    try:
        send("stop", 1.0)
    except Exception:
        pass
    try:
        p.wait(timeout=60)
    except Exception:
        p.kill()
    OUT.write_text("\n".join(lines), encoding="utf-8")

print("\n===== SUMMARY =====")
if failures:
    print("FAILURES:", failures)
    raise SystemExit(1)
print("ALL_PASS")