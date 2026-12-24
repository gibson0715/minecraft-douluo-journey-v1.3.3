# -*- coding: utf-8 -*-
"""V1.2.5 探针：动态验证 13 位 Boss 的 do_* 与 spawn_* 两条路径生成后的 Health 与 max_health 均为原值 ×25。

实现要点：
- 不进入 douluo:boss_arena（那里有空场每秒清理 dl_boss 的规则，且 Carpet 假人跨维度不可靠），
  直接在主世界高空 y=151 铺临时 barrier 平台测试；无在线玩家，避免 Boss AI 干扰。
- do_* 的 @s 改用平台上一只带 dl_probe_exec 标签、yaw=180 的盔甲架执行（do_* 只把 @s 用于
  title 与 at @s positioned ^ ^ ^10）。
- 每位 Boss 生成后立即查询 Health（data get）与 generic.max_health（attribute get），
  两者都必须等于 25 倍目标值。
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_boss_hp25.log"
EXPECT = {
    "titan_ape": 8500, "azure_bull_python": 9000, "ice_scorpion": 11500,
    "deep_sea_whale": 14000, "hu_lie_na": 7000, "xie_yue": 7500, "yan": 6500,
    "gu_rong": 13000, "tang_hao": 18000, "bo_sai_xi": 21500, "tang_chen": 27500,
    "tang_san": 10500, "bi_dong": 23000,
}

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
while time.time() - start < 300 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - start, 1), flush=True)
time.sleep(8.0)


def send(cmd, wait=0.08):
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)


def mark(tag, wait=0.08):
    send("say @@MARK " + tag, wait)


send("gamerule doMobSpawning false", 0.12)
send("gamerule doWeatherCycle false", 0.12)
# 不生成 Bot：纯命令源 + 盔甲架执行者，避免任何在线玩家触发 Boss AI
send("player Bot kill", 0.3)
send("scoreboard objectives remove dl_probe", 0.1)
send("scoreboard objectives add dl_probe dummy", 0.12)
# 主世界 y=151 临时平台（测试存档专用）
send("execute in minecraft:overworld run forceload add -24 -24 24 24", 1.2)
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,distance=..60,limit=200]", 0.4)
# 以上命令源在 (0,0) 附近，可能没覆盖到 y=151 平台中心；用 positioned 精确清一次
send("execute in minecraft:overworld positioned 0.5 151 0.5 run kill @e[type=!minecraft:player,distance=..40]", 0.4)
send("execute in minecraft:overworld run fill -20 150 -20 20 150 20 minecraft:barrier", 0.4)
send("execute in minecraft:overworld run fill -20 151 -20 20 160 20 minecraft:air", 0.4)
send('execute in minecraft:overworld run summon minecraft:armor_stand 0.5 151 5.5 {Tags:["dl_probe_exec"],NoGravity:1b,NoBasePlate:1b,Invulnerable:1b,Rotation:[180f,0f]}', 0.4)
send("execute in minecraft:overworld if entity @e[type=armor_stand,tag=dl_probe_exec] run say @@EXEC_READY", 0.15)
time.sleep(0.6)

for prefix in ("do_", "spawn_"):
    for key in EXPECT:
        send("execute as @e[type=armor_stand,tag=dl_probe_exec] at @s run kill @e[type=!minecraft:player,tag=!dl_probe_exec,distance=..40]", 0.35)
        if prefix == "do_":
            send(f"execute as @e[type=armor_stand,tag=dl_probe_exec,limit=1] at @s run function douluo:gameplay/boss/do_{key}", 0.55)
        else:
            send(f"execute in minecraft:overworld positioned 0.5 151 5.5 run function douluo:gameplay/boss/spawn_{key}", 0.55)
        tag = f"dl_boss_{key}"
        send(f"execute in minecraft:overworld store result score #hp dl_probe run data get entity @e[type=!minecraft:player,tag={tag},limit=1] Health", 0.2)
        mark(f"{prefix}{key}_HP")
        send("scoreboard players get #hp dl_probe", 0.2)
        send(f"execute in minecraft:overworld store result score #mx dl_probe run attribute @e[type=!minecraft:player,tag={tag},limit=1] minecraft:generic.max_health get", 0.2)
        mark(f"{prefix}{key}_MAX")
        send("scoreboard players get #mx dl_probe", 0.2)
        send("execute as @e[type=armor_stand,tag=dl_probe_exec] at @s run kill @e[type=!minecraft:player,tag=!dl_probe_exec,distance=..40]", 0.3)

time.sleep(0.8)
send("execute as @e[type=armor_stand,tag=dl_probe_exec] at @s run kill @e[type=!minecraft:player,tag=!dl_probe_exec,distance=..40]", 0.3)
send("execute in minecraft:overworld run kill @e[type=armor_stand,tag=dl_probe_exec]", 0.2)
send("stop", 1.0)
try:
    p.wait(timeout=120)
except Exception:
    p.kill()
print("exit", p.returncode, flush=True)

text = "\n".join(lines)
raw_lines = text.splitlines()


def after(tag):
    for i, l in enumerate(raw_lines):
        if ("@@MARK " + tag) in l:
            for l2 in raw_lines[i + 1: i + 8]:
                if "@@MARK " in l2:
                    break
                m = re.search(r"#(?:hp|mx) has (\d+)", l2)
                if m:
                    return int(m.group(1))
                if "No entity was found" in l2 or "No entity" in l2:
                    return None
    return None


bad = []
for prefix in ("do_", "spawn_"):
    for key, exp in EXPECT.items():
        hp = after(f"{prefix}{key}_HP")
        mx = after(f"{prefix}{key}_MAX")
        ok = hp == exp and mx == exp
        print(f"{prefix}{key:18s} HP={hp} MAX={mx} expect={exp} {'OK' if ok else 'BAD'}")
        if not ok:
            bad.append((prefix, key, hp, mx, exp))

errs = {k: len(re.findall(k, text)) for k in [
    r"Failed to load function", r"Couldn't parse", r"Unknown or incomplete command",
    r"Invalid command", r"Failed to execute", r"Mixin apply error", r"InvalidMixinException",
]}
print("exec ready:", "@@EXEC_READY" in text)
print("bad:", len(bad), bad[:5])
print("errors:", errs)
print("mod line:", [l.strip() for l in raw_lines if "douluoui 1." in l][:2])
print("total lines:", len(lines))
print("RESULT:", "PASS" if not bad and all(v == 0 for v in errs.values()) else "FAIL")