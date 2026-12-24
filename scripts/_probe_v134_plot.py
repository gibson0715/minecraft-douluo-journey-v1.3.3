# -*- coding: utf-8 -*-
"""V1.3.4 三重瓶颈专项探针：2A 卡级只蓄满当前 1 级、新档门槛、旧档补票、second_tick 生效。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v134_plot_out.txt"
lines = []
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:220]) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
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
time.sleep(4.0)
boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid|Exception", l)]
check("no_boot_errors", not boot_errs, boot_errs[:4])


def send(cmd, wait=0.28):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.35):
    return "\n".join(send(cmd, wait))


def gs(who, obj):
    s = out(f"scoreboard players get {who} {obj}", 0.25)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def ss(who, obj, v):
    send(f"scoreboard players set {who} {obj} {v}", 0.1)


def has_tag(tag):
    ss("#probe", "probe_obj", 0)
    send(f"execute if entity @a[name=mp1,tag={tag}] run scoreboard players set #probe probe_obj 1", 0.2)
    return gs("#probe", "probe_obj") == 1


def clear_pass_tags():
    for t in ["dl_plot_pass_1", "dl_plot_pass_2", "dl_plot_pass_3", "dl_plot_pass_4", "dl_plot_pass_5",
              "dl_plot_pass_6", "dl_plot_pass_7", "dl_plot_pass_8", "dl_plot_pass_9"]:
        send(f"tag mp1 remove {t}", 0.07)


def gate():
    send("execute as mp1 at @s run function douluo:gameplay/train/plot_gate", 0.45)


send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5)
time.sleep(1.0)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("gamemode survival mp1", 0.2)
send("effect give mp1 minecraft:resistance 9999 4", 0.2)
send("advancement revoke mp1 everything", 0.5)
# 先归零分数，再清标签，避免 second_tick 用旧进度补票
for sc in ["dl_awakened", "dl_rings", "dl_plot_step", "dl_plot_cap", "dl_cap", "dl_exp",
           "dl_exp_need", "dl_exp_cfg", "dl_b23", "dl_b24", "dl_b28", "dl_b39", "dl_b19", "dl_b9", "dl_b8",
           "dl_b13", "dl_b6", "dl_b31", "dl_b21", "dl_story", "dl_tm_story", "dl_seagod", "dl_god_done"]:
    ss("mp1", sc, 0)
ss("mp1", "dl_power", 10)
clear_pass_tags()

# 1) 新档卡在 10 级：只能蓄满 1 级，不可升到 11
ss("mp1", "dl_awakened", 1); ss("mp1", "dl_rings", 1)
gate()
check("new_step1", gs("mp1", "dl_plot_step") == 1, gs("mp1", "dl_plot_step"))
check("new_cap10", gs("mp1", "dl_plot_cap") == 10, gs("mp1", "dl_plot_cap"))
send("execute as mp1 at @s run function douluo:gameplay/train/refresh", 0.35)
check("refresh_cap10", gs("mp1", "dl_cap") == 10, gs("mp1", "dl_cap"))
ss("mp1", "dl_exp", 999999)
send("execute as mp1 at @s run function douluo:gameplay/train/resolve", 0.4)
check("blocked_power10", gs("mp1", "dl_power") == 10, gs("mp1", "dl_power"))
exp_now = gs("mp1", "dl_exp"); need_now = gs("mp1", "dl_exp_need")
check("exp_clamped_to_need", need_now is not None and need_now > 0 and exp_now == need_now, (exp_now, need_now))

# 2) 完成第 1 档条件（序章+第一环+5 个成就），second_tick 自动放行到 20
for adv in ["meditate_first", "possess", "skill_first", "ring_1", "level_10"]:
    send(f"advancement grant mp1 only douluo:gameplay/{adv}", 0.16)
time.sleep(2.4)
check("auto_pass1", has_tag("dl_plot_pass_1"))
check("auto_step2", gs("mp1", "dl_plot_step") == 2, gs("mp1", "dl_plot_step"))
check("auto_cap20", gs("mp1", "dl_plot_cap") == 20, gs("mp1", "dl_plot_cap"))
send("execute as mp1 at @s run function douluo:gameplay/train/refresh", 0.35)
check("refresh_cap20", gs("mp1", "dl_cap") == 20, gs("mp1", "dl_cap"))
ss("mp1", "dl_exp", 999999)
send("execute as mp1 at @s run function douluo:gameplay/train/resolve", 0.5)
check("can_level_after_pass1", gs("mp1", "dl_power") >= 11, gs("mp1", "dl_power"))

# 3) 第 2 档不满足不应放行
send("tag mp1 remove dl_plot_pass_2", 0.1)
ss("mp1", "dl_power", 20); ss("mp1", "dl_rings", 1); ss("mp1", "dl_b23", 0); ss("mp1", "dl_story", 0)
gate()
check("gate2_denied", not has_tag("dl_plot_pass_2"))
ss("mp1", "dl_rings", 2); ss("mp1", "dl_b23", 1); ss("mp1", "dl_story", 7)
send("advancement grant mp1 only douluo:gameplay/boss/hu_lie_na", 0.2)
gate()
check("gate2_pass", has_tag("dl_plot_pass_2"))
check("gate2_step3", gs("mp1", "dl_plot_step") == 3, gs("mp1", "dl_plot_step"))
check("gate2_cap30", gs("mp1", "dl_plot_cap") == 30, gs("mp1", "dl_plot_cap"))

# 4) 旧档补票：35 级自动视为通过 1~3 档，卡 40
for t in ["dl_plot_pass_1", "dl_plot_pass_2", "dl_plot_pass_3", "dl_plot_pass_4"]:
    send(f"tag mp1 remove {t}", 0.08)
ss("mp1", "dl_power", 35)
gate()
check("old_pass1", has_tag("dl_plot_pass_1"))
check("old_pass3", has_tag("dl_plot_pass_3"))
check("old_not_pass4", not has_tag("dl_plot_pass_4"))
check("old_step4_cap40", gs("mp1", "dl_plot_step") == 4 and gs("mp1", "dl_plot_cap") == 40,
      (gs("mp1", "dl_plot_step"), gs("mp1", "dl_plot_cap")))

# 清理假人与停服
send("kill mp1", 0.25)
send("stop", 1.5)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
print("\n===== SUMMARY =====")
print("ALL_PASS" if not failures else "FAILED: " + ", ".join(failures))