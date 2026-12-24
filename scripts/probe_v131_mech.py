# -*- coding: utf-8 -*-
"""V1.3.1 机制探针：Boss 方案甲（多人血量/二阶段/狂暴/领域）+ 唐门双 Boss 叠加 + 无函数错误。"""
import re
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = ROOT / "work_gameplay" / "probe_v131_mech_out.txt"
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
time.sleep(10.0)


def send(cmd, wait=0.5):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def send_batch(cmds, wait=1.2):
    for c in cmds:
        p.stdin.write(c + "\n")
    p.stdin.flush()
    time.sleep(wait)


def cmd_out(cmd, wait=0.6):
    return " ".join(send(cmd, wait))


def attr_max(sel, dim=None):
    c = f"attribute {sel} minecraft:generic.max_health get"
    out = cmd_out((f"execute in {dim} run " if dim else "") + c)
    m = re.search(r"Value of attribute .*? is ([\d.]+)", out)
    if not m:
        m = re.search(r"\bis ([\d.]+)", out)
    return float(m.group(1)) if m else None


def spawn_bot(name):
    send(f"player {name} spawn", 2.2)
    time.sleep(1.0)
    send(f"gamemode survival {name}", 0.35)
    send(f"effect give {name} minecraft:resistance 9999 4", 0.3)
    send(f"effect give {name} minecraft:instant_health 1 10", 0.25)


# 清理旧测试实体
send("kill @e[tag=dl_boss_tang_hao]", 0.4)
send("kill @e[tag=dl_boss_tangmen_trial]", 0.4)
send("kill @e[tag=dl_boss_model_tang_hao]", 0.3)
send("kill @e[tag=dl_boss_anchor_tang_hao]", 0.3)

spawn_bot("mp1")
spawn_bot("mp2")
send("scoreboard players set #arena dl_arena_stage 0", 0.2)
send("scoreboard players set #arena dl_arena_timer 0", 0.2)
send("execute in minecraft:overworld run kill @e[tag=dl_boss_fx]", 0.3)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", 0.25)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_tang_hao]", 0.25)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_tang_hao]", 0.25)
# 先给玩家打 tag 并传送，同一批次最后再置 busy=1，避免 arena_watch 抢先判定“无人在场”而 arena_reset
send_batch(["tag mp1 add dl_in_arena", "execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", "tag mp2 add dl_in_arena", "execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0", "scoreboard players set #arena dl_arena_busy 1"], 1.0)
time.sleep(5.0)

# 1) 唐昊：两人在场 → 2 倍血量
send("execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/spawn_tang_hao", 3.2)
time.sleep(1.0)
send("execute in douluo:boss_arena run tp mp1 0.5 26 8.5 0 0", 0.5)
time.sleep(2.5)
sel = "@e[type=minecraft:vindicator,tag=dl_boss_tang_hao,limit=1]"
hp2 = attr_max(sel, "douluo:boss_arena")
check("tanghao_spawned", cmd_out("execute in douluo:boss_arena run data get entity " + sel + " Health").find("has") >= 0
      or hp2 is not None, hp2)
check("tanghao_2players_double_hp", hp2 is not None and 90000 <= hp2 <= 94000, hp2)

# 第二人离开，血量不应缩小
send("execute in douluo:boss_arena run tp mp2 9000 200 9000", 0.5)
time.sleep(2.5)
hp_still = attr_max(sel, "douluo:boss_arena")
check("tanghao_hp_not_shrink_when_leave", hp_still is not None and 90000 <= hp_still <= 94000, hp_still)

# 2) 二阶段 + 本命领域：压到 55% 血 → 领域/FX 出现
send(f"execute in douluo:boss_arena run data modify entity {sel} Health set value 50000.0f", 0.6)
time.sleep(2.5)
fx = cmd_out("execute in minecraft:overworld run execute store result score #fx dl_tmp run execute if entity @e[tag=dl_boss_fx,distance=..64]")
# 用 say 标记检测领域/二阶段特效实体是否生成，并检查玩家被施加领域效果
fx_yes = " @@FX_YES" in cmd_out("execute in douluo:boss_arena positioned 0.5 26 8.5 if entity @e[tag=dl_boss_fx,distance=..80] run say @@FX_YES", 0.6)
eff_out = cmd_out("data get entity mp1 ActiveEffects", 0.6)
has_domain_fx = fx_yes or ("slowness" in eff_out.lower() or "weakness" in eff_out.lower())
check("tanghao_phase2_domain_fx_spawned", has_domain_fx, (fx_yes, eff_out[-180:]))

# HP 压到 30% → 狂暴触发（只验证仍存活、FX 持续存在、无异常）
send(f"execute in douluo:boss_arena run data modify entity {sel} Health set value 25000.0f", 0.6)
time.sleep(2.0)
num_out2 = cmd_out("scoreboard players get #fxnum dl_tmp", 0.3)
check("tanghao_alive_in_enrage", "has" in cmd_out("execute in douluo:boss_arena run data get entity " + sel + " Health"))

# 退出 Boss 竞技场（清 tag / busy，让 arena 自行回收），再进入唐门段
send("tag @a remove dl_in_arena", 0.2)
send("scoreboard players set #arena dl_arena_busy 0", 0.3)
send("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss_tang_hao]", 0.3)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_model_tang_hao]", 0.25)
send("execute in douluo:boss_arena run kill @e[tag=dl_boss_anchor_tang_hao]", 0.25)

# 3) 唐门双 Boss 之一：机关傀·墨问在 2 人时血量翻倍（从 19500 → 39000）
send("scoreboard players set mp1 dl_power 99", 0.25)
send("scoreboard players set mp2 dl_power 99", 0.25)
send("execute in minecraft:overworld run tp @a[name=mp1] 0.5 100 0.5", 0.6)
send("execute in douluo:tangmen_realm run tp @a[name=mp2] -40.5 -16 -56.5 90 0", 0.6)
time.sleep(9.0)
# Carpet 假人 name= 选择器用 spawn 时的小写名
send("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 1.2)
# start_trial 内部会把 @s 的抗性重置为 3 秒；测试假人立刻补回长抗性，避免被试炼技能打死导致 Boss 被“无人在场”清理
send("effect give mp1 minecraft:resistance 9999 4", 0.25)
send("effect give mp2 minecraft:resistance 9999 4", 0.25)
send("effect give mp1 minecraft:instant_health 1 10", 0.25)
send("effect give mp2 minecraft:instant_health 1 10", 0.25)
send("execute in douluo:tangmen_realm run tp @a[name=mp2] -40.5 -16 -56.5 90 0", 0.5)
time.sleep(3.5)
sel2 = "@e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial,limit=1]"
out_tm = cmd_out("execute in douluo:tangmen_realm run attribute " + sel2 + " minecraft:generic.max_health get", 0.7)
m_tm = re.search(r"Value of attribute .*? is ([\d.]+)", out_tm)
hp_tm = float(m_tm.group(1)) if m_tm else None
check("tangmen_trial_2players_double_hp", hp_tm is not None and 38500 <= hp_tm <= 39500, hp_tm)

# 清理测试实体
send("execute in douluo:tangmen_realm run kill @e[tag=dl_boss_tangmen_trial]", 0.4)
send("execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_tangmen_trial]", 0.35)
send("execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_tangmen_trial]", 0.35)
send("scoreboard players set @a[name=mp1] dl_tm_fight 0", 0.3)
send("scoreboard players set #arena dl_arena_busy 0", 0.3)
send("kill @e[tag=dl_boss_tang_hao]", 0.4)
send("kill @e[tag=dl_boss_model_tang_hao]", 0.35)
send("kill @e[tag=dl_boss_anchor_tang_hao]", 0.35)

errs = [l for l in lines if ("Failed to execute function" in l or "Couldn't load" in l or "Error:" in l
                             or "MinecraftException" in l or "Unknown or incomplete command" in l
                             or "Failed to load function" in l or "Parsing error" in l)
        and "UnsatisfiedLinkError" not in l and "required native library" not in l and "e4mc" not in l]
check("no_datapack_runtime_errors", not errs, errs[:5])

send("stop", 1.0)
try:
    p.wait(timeout=25)
except Exception:
    p.kill()
f.close()
print("\nRESULT:", "ALL PASS" if not failures else f"FAIL {failures}", flush=True)
raise SystemExit(0 if not failures else 1)
