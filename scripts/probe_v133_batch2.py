# -*- coding: utf-8 -*-
"""V1.3.3 第二批专项探针：静态结构 + 无头服务端运行验证（回蓝、真身 15s/60s、附体、首领 2800 HP / 中性载体 / 动态挑战）。"""
import re, subprocess, threading, time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
WP = ROOT / "work_gameplay"
DP = WP / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
JAR = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.1.jar"
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "probe_v133_batch2_out.txt"
failures = []
lines = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


SK = DP / "skills"
BOSS = DP / "boss"
# 静态：单一伤害源（w5_s2 两个站点覆盖同一剑气，其余每个技能 0/1 条直伤）
multi = []
for f in sorted(SK.glob("w*_s*.mcfunction")):
    n = len(re.findall(r"run damage @s [0-9.]+ minecraft:", f.read_text(encoding="utf-8")))
    if n > 1 and f.name != "w5_s2.mcfunction":
        multi.append((f.name, n))
check("static_single_damage_source_all_skills", not multi, multi[:6])
w5s2 = (SK / "w5_s2.mcfunction").read_text(encoding="utf-8")
check("w5_s2_two_station_64", w5s2.count("run damage @s 64 ") == 2, w5s2.count("run damage @s 64 "))
check("w5_s1_46_single", len(re.findall(r"run damage @s [0-9.]+", (SK / "w5_s1.mcfunction").read_text(encoding="utf-8"))) == 1)
check("w5_s4_104_single", "run damage @s 104.0" in (SK / "w5_s4.mcfunction").read_text(encoding="utf-8"))
check("w13_s1_solo_bolt", "run damage @s 22.0" in (SK / "w13_s1.mcfunction").read_text(encoding="utf-8"))
check("res_window_w13_s8", "resistance 6 1" in (SK / "w13_s8.mcfunction").read_text(encoding="utf-8"))
check("res_window_w16_s6", "resistance 3 4" in (SK / "w16_s6.mcfunction").read_text(encoding="utf-8"))
hu = (BOSS / "spawn_hu_lie_na.mcfunction").read_text(encoding="utf-8")
check("static_hu_neutral_2800", "summon minecraft:vindicator" in hu and "Base:2800.0d" in hu and "witch" not in hu)
for k, hp in [("xie_yue", 2800), ("tang_hao", 11800), ("deep_sea_whale", 32500)]:
    t = (BOSS / ("spawn_" + k + ".mcfunction")).read_text(encoding="utf-8")
    check("static_hp_" + k, ("Base:%d.0d" % hp) in t)

# 启动无头服务端
f = open(OUT, "w", encoding="utf-8")
p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)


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
time.sleep(8.0)


def send(cmd, wait=0.5):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def cmd_out(cmd, wait=0.6):
    return " ".join(send(cmd, wait))


send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp1", 0.3)
send("effect give mp1 minecraft:resistance 9999 4", 0.3)
send("execute in douluo:slaughter_city run tp mp1 0.5 40 30 0 0", 0.5)
time.sleep(2.0)

# 1) 回蓝：80 级自然 2/s + floor(80/20)=4/s => 5 秒约 +30
send("scoreboard players set mp1 dl_power 80", 0.2)
send("scoreboard players set mp1 dl_mana 0", 0.2)
send("scoreboard players set mp1 dl_mana_max 200", 0.2)
send("scoreboard players set mp1 dl_mana_extra 0", 0.2)
time.sleep(5.2)
mo = cmd_out("scoreboard players get mp1 dl_mana", 0.5)
mm = re.search(r"has (-?\d+)", mo)
check("mana_regen_lv80_about_30_in_5s", mm is not None and 24 <= int(mm.group(1)) <= 36, mo.strip()[:90])

# 2) 真身：15 秒计时 / 60 秒冷却 / dl_zhen_on
send("scoreboard players set mp1 dl_rings 7", 0.2)
send("scoreboard players set mp1 dl_cd_true 0", 0.2)
send("scoreboard players set mp1 dl_wuhun 5", 0.2)
send("execute as mp1 run function douluo:gameplay/skills/w5_s7", 0.8)
z1 = cmd_out("data get entity mp1 Tags", 0.5)
zt = cmd_out("scoreboard players get mp1 dl_zhen_time", 0.4)
zc = cmd_out("scoreboard players get mp1 dl_cd_true", 0.4)
check("zhen_tag_on", '"dl_zhen_on"' in z1, z1[:140])
check("zhen_timer_300", re.search(r"has (\d+)", zt) and 250 <= int(re.search(r"has (\d+)", zt).group(1)) <= 300, zt.strip()[:80])
check("zhen_cd_1200", re.search(r"has (\d+)", zc) and 1120 <= int(re.search(r"has (\d+)", zc).group(1)) <= 1200, zc.strip()[:80])
send("scoreboard players set mp1 dl_zhen_time 2", 0.2)
time.sleep(2.2)
z2 = cmd_out("data get entity mp1 Tags", 0.5)
check("zhen_auto_end_removes_tag", '"dl_zhen_on"' not in z2, z2[:140])

# 3) 附体标记不再被每秒清除
send("scoreboard players set mp1 dl_awakened 1", 0.2)
send("scoreboard players set mp1 dl_wuhun 2", 0.2)
send("execute as mp1 run function douluo:gameplay/wuhun/on_form_2", 0.6)
time.sleep(2.3)
p1 = cmd_out("data get entity mp1 Tags", 0.5)
check("possess_tag_persists", '"dl_possessing"' in p1, p1[:160])
send("execute as mp1 run function douluo:gameplay/wuhun/off", 0.5)

# 4) 胡列娜 2800 HP 中性载体；等级 80 + 动态挑战 -> 2800 * (1 + 0.25*6) = 7000
send("scoreboard players set mp1 dl_power 20", 0.2)
send("tag mp1 remove dl_dyn_challenge", 0.2)
send("tp mp1 100 40 100", 0.4)
send("execute at mp1 run function douluo:gameplay/boss/spawn_hu_lie_na", 1.0)
time.sleep(2.5)
h1 = cmd_out("execute at mp1 run attribute @e[type=minecraft:vindicator,tag=dl_boss_hu_lie_na,limit=1,sort=nearest] minecraft:generic.max_health get", 0.6)
m1 = re.search(r"is ([\d.]+)", h1)
check("hu_lie_na_base_2800_player_not_witch", m1 is not None and abs(float(m1.group(1)) - 2800) < 30, h1.strip()[:140])
send("kill @e[type=minecraft:vindicator,tag=dl_boss_hu_lie_na]", 0.5)
send("kill @e[tag=dl_boss_anchor_hu_lie_na]", 0.3)
send("kill @e[tag=dl_boss_model_hu_lie_na]", 0.3)
send("scoreboard players set mp1 dl_power 80", 0.2)
send("tag mp1 add dl_dyn_challenge", 0.2)
send("execute at mp1 run function douluo:gameplay/boss/spawn_hu_lie_na", 1.0)
time.sleep(3.0)
h2 = cmd_out("execute at mp1 run attribute @e[type=minecraft:vindicator,tag=dl_boss_hu_lie_na,limit=1,sort=nearest] minecraft:generic.max_health get", 0.6)
m2 = re.search(r"is ([\d.]+)", h2)
check("hu_lie_na_dynamic_lv80_7000", m2 is not None and abs(float(m2.group(1)) - 7000) < 80, h2.strip()[:140])
send("kill @e[type=minecraft:vindicator,tag=dl_boss_hu_lie_na]", 0.4)
send("kill @e[tag=dl_boss_anchor_hu_lie_na]", 0.3)
send("kill @e[tag=dl_boss_model_hu_lie_na]", 0.3)

# 5) 双人倍率 1.7：mp2 在场时召唤邪月 -> 2800 * 1.7 = 4760
send("player mp2 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp2", 0.3)
send("tp mp2 100 40 101 0 0", 0.5)
send("tp mp1 100 40 100 0 0", 0.4)
send("scoreboard players set mp2 dl_power 20", 0.2)
send("tag mp1 remove dl_dyn_challenge", 0.2)
send("tp mp1 100 40 100", 0.3)
time.sleep(0.6)
send("kill @e[tag=dl_boss_xie_yue]", 0.4)
send("kill @e[tag=dl_boss_anchor_xie_yue]", 0.3)
send("kill @e[tag=dl_boss_model_xie_yue]", 0.3)
send("execute at mp1 positioned 100 40 100 run function douluo:gameplay/boss/spawn_xie_yue", 1.0)
time.sleep(3.0)
h3 = cmd_out("execute at mp1 run attribute @e[type=minecraft:vindicator,tag=dl_boss_xie_yue,limit=1,sort=nearest] minecraft:generic.max_health get", 0.6)
m3 = re.search(r"is ([\d.]+)", h3)
check("xie_yue_2p_4760", m3 is not None and abs(float(m3.group(1)) - 4760) < 80, h3.strip()[:140])

errs = [l for l in lines if "Failed to execute" in l or "Unknown or incomplete command" in l or "error:" in l.lower()]
check("no_command_errors", not errs, errs[:3])
p.stdin.write("stop\n")
p.stdin.flush()
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
f.close()
print("\nRESULT:", "ALL PASS" if not failures else "FAIL " + str(failures), flush=True)