# -*- coding: utf-8 -*-
"""V1.3.1 神位系统 / 第十魂技门槛 / 神位属性 / FTB 主线同步探针（服务端无头）。"""
import re
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = ROOT / "work_gameplay" / "probe_v131_god_out.txt"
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
time.sleep(12.0)  # 等首次区块加载/世界启动卡顿结束


def send(cmd, wait=0.55):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    out = lines[i:]
    # 等待命令确实被服务端处理（最多再 2.5s）
    t = time.time()
    while time.time() - t < 2.5 and not any(("Executed" in l or "has " in l or "Value of" in l or "Set [" in l
                                              or "Gave " in l or "Found " in l or "No items" in l or "Changed" in l
                                              or "Cleared" in l or "Set the" in l or "joined" in l or "Summoned" in l
                                              or "Added" in l or "Removed" in l or "Unknown" in l or "error" in l.lower())
                                              for l in out):
        time.sleep(0.1)
        out = lines[i:]
    time.sleep(0.15)
    return lines[i:]


def score(name, obj):
    out = send(f"scoreboard players get {name} {obj}", 0.45)
    for l in reversed(out):
        m = re.search(r"has\s+(-?\d+)|is\s+(-?\d+)", l)
        if m:
            return int(m.group(1) if m.group(1) is not None else m.group(2))
    return None


def attr(name, attrib):
    out = " ".join(send(f"attribute {name} minecraft:{attrib} get", 0.5))
    m = re.search(r"\bis\s+([\d.]+)", out)
    return float(m.group(1)) if m else None


def spawn_bot(name):
    send(f"player {name} spawn", 2.2)
    time.sleep(1.2)
    send(f"gamemode survival {name}", 0.45)
    send(f"effect give {name} minecraft:resistance 9999 4", 0.4)
    send(f"clear {name}", 0.4)


def set_scores(name, pairs):
    for sc, val in pairs:
        send(f"scoreboard players set {name} {sc} {val}", 0.3)


# ===== 1) 基础：未成神，第十魂技被门槛拦住 =====
spawn_bot("gprobe1")
set_scores("gprobe1", [("dl_awakened", 1), ("dl_power", 99), ("dl_rings", 9), ("dl_wuhun", 1),
                       ("dl_god_id", 0), ("dl_god_done", 0), ("dl_god_skill", 0), ("dl_god_ring", 0), ("dl_ring10", 0),
                       ("dl_god", 0), ("dl_mana", 500), ("dl_cd_skill10", 0), ("dl_story", 0), ("dl_ftb_story", 0)])
for t in ["dl_god", "dl_god_seagod", "dl_god_food", "dl_god_asura", "dl_god_angel", "dl_boss_bi_dong_win",
          "dl_boss_whale_win", "dl_killing_domain_awakened"]:
    send(f"tag gprobe1 remove {t}", 0.25)

hp_before = attr("gprobe1", "generic.max_health")
check("player_growth_hp_applied", hp_before is not None and hp_before > 20.0, hp_before)

send("execute as gprobe1 run function douluo:gameplay/skills/unlock_w1", 0.6)
# 第 10 魂技不该由第九环解锁
time.sleep(0.4)
mana_before_block = score("gprobe1", "dl_mana")
send("execute as gprobe1 run function douluo:gameplay/skills/cast_10", 0.7)
mana_after_block = score("gprobe1", "dl_mana")
check("cast10_blocked_no_mana_cost", mana_before_block is not None and mana_after_block == mana_before_block,
      (mana_before_block, mana_after_block))
check("cast10_blocked_no_cooldown", score("gprobe1", "dl_cd_skill10") == 0, score("gprobe1", "dl_cd_skill10"))
check("god_skill_still_zero", score("gprobe1", "dl_god_skill") == 0, score("gprobe1", "dl_god_skill"))
check("ring10_not_set_before_god", (score("gprobe1", "dl_ring10") or 0) == 0, score("gprobe1", "dl_ring10"))

# ===== 2) 食神宴：缺食材不继承、不扣物品 =====
send("give gprobe1 minecraft:bread 1", 0.4)
send("give gprobe1 minecraft:cooked_beef 1", 0.4)
send("execute as gprobe1 run function douluo:gameplay/god/trial_food", 0.8)
check("god_done_still_zero_after_partial", score("gprobe1", "dl_god_done") == 0, score("gprobe1", "dl_god_done"))
out = " ".join(send("clear gprobe1 minecraft:bread 0", 0.5))
check("partial_food_not_consumed", "Found 1 matching" in out, out[-120:])

# 补齐食材 → 继承食神位
for it in ["minecraft:golden_apple 1", "minecraft:cake 1", "minecraft:honey_bottle 1"]:
    send("give gprobe1 " + it, 0.4)
send("execute as gprobe1 run function douluo:gameplay/god/trial_food", 1.2)
check("ascend_food_ok", score("gprobe1", "dl_god_done") == 1 and score("gprobe1", "dl_god_id") == 5,
      (score("gprobe1", "dl_god_done"), score("gprobe1", "dl_god_id")))
out = " ".join(send("clear gprobe1 minecraft:bread 0", 0.5))
check("food_bread_consumed", "No items" in out or "Found 0" in out, out[-120:])
out = " ".join(send("clear gprobe1 minecraft:cake 0", 0.5))
check("food_cake_consumed", "No items" in out or "Found 0" in out, out[-120:])
check("god_ring_and_skill_granted", score("gprobe1", "dl_god_ring") == 1 and score("gprobe1", "dl_god_skill") == 1,
      (score("gprobe1", "dl_god_ring"), score("gprobe1", "dl_god_skill")))
check("ring10_score_set", score("gprobe1", "dl_ring10") == 6, score("gprobe1", "dl_ring10"))

# ===== 3) +30% 全属性 =====
time.sleep(1.5)
hp = attr("gprobe1", "generic.max_health")
atk = attr("gprobe1", "generic.attack_damage")
spd = attr("gprobe1", "generic.movement_speed")
check("god_hp_plus_30pct", hp is not None and hp_before is not None and abs(hp / hp_before - 1.30) < 0.01,
      (hp_before, hp))
check("god_atk_plus_30pct", atk is not None and atk > 1.25, atk)
check("god_speed_plus_30pct", spd is not None and spd > 0.125, spd)

# ===== 4) 单神位互斥 =====
for fn in ["ascend_asura", "ascend_angel", "ascend_seagod", "ascend_rakshasa", "ascend_jiucai"]:
    send(f"execute as gprobe1 run function douluo:gameplay/god/{fn}", 0.45)
check("one_god_only", score("gprobe1", "dl_god_id") == 5 and score("gprobe1", "dl_god_done") == 1,
      (score("gprobe1", "dl_god_id"), score("gprobe1", "dl_god_done")))

# ===== 5) 成神后第十魂技可用（扣 100 魂力+进冷却）=====
send("scoreboard players set gprobe1 dl_cd_skill10 0", 0.35)
time.sleep(0.3)
mana_before_cast = score("gprobe1", "dl_mana")
send("execute as gprobe1 run function douluo:gameplay/skills/cast_10", 0.25)
mana_after_cast = score("gprobe1", "dl_mana")
cd_after_cast = score("gprobe1", "dl_cd_skill10")
check("cast10_works_after_god", mana_after_cast is not None and mana_before_cast is not None
      and mana_after_cast <= mana_before_cast - 90 and cd_after_cast is not None and cd_after_cast > 500,
      (mana_before_cast, mana_after_cast, cd_after_cast))

# ===== 6) 九彩神女：缺料不继承 → 补齐成功 =====
spawn_bot("gprobe2")
set_scores("gprobe2", [("dl_awakened", 1), ("dl_power", 99), ("dl_rings", 9), ("dl_god_id", 0),
                       ("dl_god_done", 0), ("dl_god_skill", 0), ("dl_god", 0)])
send("give gprobe2 minecraft:red_dye 1", 0.35)
send("execute as gprobe2 run function douluo:gameplay/god/trial_jiucai", 0.8)
check("jiucai_partial_no_god", score("gprobe2", "dl_god_done") == 0, score("gprobe2", "dl_god_done"))
out = " ".join(send("clear gprobe2 minecraft:red_dye 0", 0.5))
check("jiucai_partial_not_consumed", "Found 1 matching" in out, out[-100:])
for c in ["orange", "yellow", "lime", "blue", "purple", "magenta", "cyan", "pink"]:
    send(f"give gprobe2 minecraft:{c}_dye 1", 0.3)
send("execute as gprobe2 run function douluo:gameplay/god/trial_jiucai", 1.1)
check("ascend_jiucai_ok", score("gprobe2", "dl_god_done") == 1 and score("gprobe2", "dl_god_id") == 6,
      (score("gprobe2", "dl_god_done"), score("gprobe2", "dl_god_id")))
out = " ".join(send("clear gprobe2 minecraft:pink_dye 0", 0.5))
check("jiucai_dyes_consumed", "No items" in out or "Found 0" in out, out[-100:])

# ===== 7) 老存档海神迁移 =====
spawn_bot("gprobe3")
set_scores("gprobe3", [("dl_god_id", 0), ("dl_god_done", 0), ("dl_god_skill", 0), ("dl_god", 1)])
send("tag gprobe3 add dl_god_seagod", 0.35)
send("execute as gprobe3 run function douluo:gameplay/god/tick", 0.8)
check("old_seagod_migrates", score("gprobe3", "dl_god_id") == 1 and score("gprobe3", "dl_god_done") == 1,
      (score("gprobe3", "dl_god_id"), score("gprobe3", "dl_god_done")))

# ===== 8) 海神九考 pass_9 走统一结算 =====
spawn_bot("gprobe4")
set_scores("gprobe4", [("dl_seagod", 9)])
send("execute as gprobe4 run function douluo:gameplay/seagod/pass_9", 1.2)
check("seagod_pass9_grants_god", score("gprobe4", "dl_god_done") == 1 and score("gprobe4", "dl_god_id") == 1 and score("gprobe4", "dl_god_skill") == 1,
      (score("gprobe4", "dl_god_done"), score("gprobe4", "dl_god_id"), score("gprobe4", "dl_god_skill")))

# ===== 9) FTB 主线同步 =====
send("scoreboard players set gprobe1 dl_story 3", 0.35)
send("scoreboard players set gprobe1 dl_ftb_story 0", 0.35)
send("execute as gprobe1 run function douluo:gameplay/storyline/ftb_sync", 0.9)
check("ftb_story_synced_score", score("gprobe1", "dl_ftb_story") == 3, score("gprobe1", "dl_ftb_story"))

# ===== 10) 运行时错误检查 =====
errs = [l for l in lines if ("Failed to execute function" in l or "Couldn't load" in l or "Error:" in l
                             or "MinecraftException" in l or "Unknown or incomplete command" in l
                             or "Failed to load function" in l or "Parsing error" in l)
        and "UnsatisfiedLinkError" not in l and "required native library" not in l and "e4mc" not in l]
check("no_datapack_runtime_errors", not errs, errs[:6])

send("stop", 1.0)
try:
    p.wait(timeout=25)
except Exception:
    p.kill()
f.close()
print("\nRESULT:", "ALL PASS" if not failures else f"FAIL {failures}", flush=True)
raise SystemExit(0 if not failures else 1)