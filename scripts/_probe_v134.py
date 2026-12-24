# -*- coding: utf-8 -*-
"""V1.3.4 功能探针 v2：三重瓶颈关键门槛、5B 新主线线索/波次/腥红祭坛、退出副本。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v134_out.txt"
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
time.sleep(5.0)

boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid|Exception", l)]
check("no_boot_errors", not boot_errs, boot_errs[:4])


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.4):
    return "\n".join(send(cmd, wait))


def get_score(who, obj):
    s = out(f"scoreboard players get {who} {obj}", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def count_entities(dim, selector):
    send("scoreboard players set #probe probe_obj 0", 0.15)
    send(f"execute in {dim} as {selector} run scoreboard players add #probe probe_obj 1", 0.35)
    return get_score("#probe", "probe_obj")


def count_near(selector):
    send("scoreboard players set #probe probe_obj 0", 0.15)
    send(f"execute as mp1 at @s as {selector} run scoreboard players add #probe probe_obj 1", 0.35)
    return get_score("#probe", "probe_obj")


def has_tag(tag):
    send("scoreboard players set #probe probe_obj 0", 0.12)
    send(f"execute if entity @a[name=mp1,tag={tag}] run scoreboard players set #probe probe_obj 1", 0.2)
    return get_score("#probe", "probe_obj") == 1


def tp(dim, coords, wait=1.1):
    send(f"execute in {dim} run tp mp1 {coords}", wait)


def click_clue(dim, coords):
    tp(dim, coords, 0.8)
    send("execute as mp1 at @s run function douluo:gameplay/storyline/clue_interact", 0.45)


send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp1", 0.2)
send("clear mp1", 0.2)
send("effect give mp1 minecraft:resistance 9999 4", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)

# 清理旧探针状态
tags = ["dl_ch1_done", "dl_ch1_track", "dl_ch1_got1", "dl_ch1_got2", "dl_ch1_got3",
        "dl_lake_got1", "dl_lake_got2", "dl_lake_got3", "dl_story_lake_clues_done",
        "dl_pharm_got1", "dl_pharm_got2", "dl_pharm_got3", "dl_story_pharmacy_done", "dl_story_pharmacy_hunt",
        "dl_arch_got1", "dl_arch_got2", "dl_arch_got3", "dl_story_archive_done", "dl_story_archive_hunt",
        "dl_shard_got1", "dl_shard_got2", "dl_shard_got3", "dl_story_shards_done",
        "dl_story_boss_fight", "dl_story_qinghe_heard", "dl_story_clear_tag", "dl_story_done",
        "dl_story_end_1", "dl_story_end_4"]
for t in tags:
    send(f"tag mp1 remove {t}", 0.08)
for sc in ["dl_story", "dl_story_clue", "dl_story_camp_wave", "dl_story_shards", "dl_story_choice1",
           "dl_story_choice2", "dl_story_path", "dl_story_final", "dl_story_end", "dl_gold"]:
    send(f"scoreboard players set mp1 {sc} 0", 0.08)

# 清理 server_test 旧世界遗留的腥红祭坛实体/中心方块
tp("douluo:scarlet_altar", "0.5 -20 0.5 0 0", 1.4)
send("execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_boss]", 0.2)
send("execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_boss_model]", 0.2)
send("execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_tentacle]", 0.2)
send("execute in douluo:scarlet_altar run kill @e[type=minecraft:marker,tag=scarlet_altar_built]", 0.2)
send("execute in douluo:scarlet_altar run kill @e[type=minecraft:text_display,tag=scarlet_altar_label]", 0.2)
tp("douluo:scarlet_altar", "5.5 -20 5.5 0 0", 0.6)
send("execute in douluo:scarlet_altar run fill 0 -20 0 0 -20 0 minecraft:air replace minecraft:redstone_lamp", 0.3)
tp("minecraft:overworld", "-1819 67 540 0 0", 1.2)
for dim, sel in [("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_clue]"),
                 ("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_foe]"),
                 ("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_ch1_foe]"),
                 ("douluo:slaughter_city", "@e[type=!minecraft:player,tag=dl_story_clue]")]:
    send(f"execute in {dim} run kill {sel}", 0.15)

# ---------- 1. 第一章：三线索 -> 哨兵 -> 接信 ----------
send("scoreboard players set mp1 dl_story 1", 0.15)
send("function douluo:gameplay/story/ensure_story_clues_ch1", 0.6)
check("ch1_clue_entities_3", count_entities("minecraft:overworld", "@e[type=minecraft:item_display,tag=dl_story_clue]") >= 3)
click_clue("minecraft:overworld", "-1825 67 543 0 0")
check("ch1_click1_tag", has_tag("dl_ch1_got1"))
check("ch1_click1_clue_score_1", get_score("mp1", "dl_story_clue") == 1, get_score("mp1", "dl_story_clue"))
click_clue("minecraft:overworld", "-1813 67 545 0 0")
click_clue("minecraft:overworld", "-1809 67 537 0 0")
check("ch1_all_clues_spawn_track", has_tag("dl_ch1_track"))
foes = count_entities("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_ch1_foe]")
check("ch1_3_sentinels", foes == 3, foes)
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_ch1_foe]", 0.3)
time.sleep(3.0)
dbg = out("execute as mp1 at @s unless entity @e[type=!minecraft:player,tag=dl_story_ch1_foe,distance=..160] run say CH1_SELECTOR_EMPTY", 0.5)
print("  [dbg] ch1 after kill:", "CH1_SELECTOR_EMPTY" in dbg, "has_done=", has_tag("dl_ch1_done"), "has_track=", has_tag("dl_ch1_track"))
check("ch1_done_after_clear", has_tag("dl_ch1_done") and not has_tag("dl_ch1_track"))
send("execute as mp1 at @s run function douluo:gameplay/storyline/step1_get_letter", 0.5)
check("ch1_letter_story2", get_score("mp1", "dl_story") == 2, get_score("mp1", "dl_story"))

# ---------- 2. 星斗湖三线索 + 三处营地波次 ----------
send("scoreboard players set mp1 dl_story 4", 0.15)
send("scoreboard players set mp1 dl_story_clue 0", 0.15)
tp("minecraft:overworld", "1966 72 424 0 0", 1.2)
send("execute at @s run kill @e[type=!minecraft:player,tag=dl_story_clue,distance=..40]", 0.2)
send("execute at @s run kill @e[type=minecraft:text_display,tag=dl_story_name,distance=..40]", 0.2)
send("function douluo:gameplay/story/ensure_story_clues_lake", 0.6)
click_clue("minecraft:overworld", "1960 73 428 0 0")
click_clue("minecraft:overworld", "1972 73 429 0 0")
click_clue("minecraft:overworld", "1966 73 417 0 0")
check("lake_clues_done", has_tag("dl_story_lake_clues_done"))
send("execute as mp1 at @s run function douluo:gameplay/storyline/step4_shibo", 0.6)
check("lake_step4_to_story5", get_score("mp1", "dl_story") == 5 and get_score("mp1", "dl_story_camp_wave") == 0,
      (get_score("mp1", "dl_story"), get_score("mp1", "dl_story_camp_wave")))
tp("minecraft:overworld", "1966 72 424 0 0", 0.8)
send("execute as mp1 at @s run function douluo:gameplay/storyline/start_camp_fight", 0.6)
check("camp_wave0_3_foes", count_entities("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_foe]") == 3)
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_foe]", 0.25)
time.sleep(2.2)
w = get_score("mp1", "dl_story_camp_wave")
foes1 = count_entities("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_foe]")
check("camp_wave1_4_foes", w == 1 and foes1 == 4, (w, foes1))
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_foe]", 0.25)
time.sleep(2.2)
w = get_score("mp1", "dl_story_camp_wave")
foes2 = count_entities("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_foe]")
check("camp_wave2_3_foes", w == 2 and foes2 == 3, (w, foes2))
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_foe]", 0.25)
time.sleep(2.2)
check("camp_finish_story6_reward", get_score("mp1", "dl_story") == 6 and get_score("mp1", "dl_gold") == 20,
      (get_score("mp1", "dl_story"), get_score("mp1", "dl_gold")))
send("execute as mp1 at @s run function douluo:gameplay/storyline/step4_shibo", 0.5)
check("camp_step4_to_story7", get_score("mp1", "dl_story") == 7, get_score("mp1", "dl_story"))

# ---------- 3. 药庐三线索 -> 精英 -> 青禾 ----------
send("scoreboard players set mp1 dl_story 8", 0.15)
send("scoreboard players set mp1 dl_story_clue 0", 0.15)
tp("minecraft:overworld", "598 85 -1693 0 0", 1.2)
send("execute at @s run kill @e[type=!minecraft:player,tag=dl_story_clue,distance=..40]", 0.2)
send("execute at @s run kill @e[type=minecraft:text_display,tag=dl_story_name,distance=..40]", 0.2)
send("function douluo:gameplay/story/ensure_story_clues_pharm", 0.6)
click_clue("minecraft:overworld", "593 85 -1689 0 0")
click_clue("minecraft:overworld", "603 85 -1689 0 0")
click_clue("minecraft:overworld", "598 85 -1699 0 0")
check("pharm_hunt_and_elite", has_tag("dl_story_pharmacy_hunt") and count_entities("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_pharmacy_elite]") == 1)
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_pharmacy_elite]", 0.25)
time.sleep(2.2)
check("pharm_done_tag", has_tag("dl_story_pharmacy_done") and not has_tag("dl_story_pharmacy_hunt"))
send("execute as mp1 at @s run function douluo:gameplay/storyline/step8_qinghe", 0.6)
check("pharm_step8_heard", has_tag("dl_story_qinghe_heard") and get_score("mp1", "dl_story") == 8)

# ---------- 4. 档案库三卷宗 -> 守卫 -> 沈墨 ----------
send("scoreboard players set mp1 dl_story 9", 0.15)
send("scoreboard players set mp1 dl_story_clue 0", 0.15)
tp("minecraft:overworld", "3572 73 1046 0 0", 1.2)
send("execute at @s run kill @e[type=!minecraft:player,tag=dl_story_clue,distance=..40]", 0.2)
send("execute at @s run kill @e[type=minecraft:text_display,tag=dl_story_name,distance=..40]", 0.2)
send("function douluo:gameplay/story/ensure_story_clues_arch", 0.6)
click_clue("minecraft:overworld", "3566 73 1050 0 0")
click_clue("minecraft:overworld", "3578 73 1050 0 0")
click_clue("minecraft:overworld", "3572 73 1040 0 0")
check("arch_hunt_2_guards", has_tag("dl_story_archive_hunt") and count_entities("minecraft:overworld", "@e[type=!minecraft:player,tag=dl_story_archive_guard]") == 2)
send("execute in minecraft:overworld run kill @e[type=!minecraft:player,tag=dl_story_archive_guard]", 0.25)
time.sleep(2.2)
check("arch_done_tag", has_tag("dl_story_archive_done") and not has_tag("dl_story_archive_hunt"))
send("execute as mp1 at @s run function douluo:gameplay/storyline/step9_shenmo", 0.5)
check("arch_step9_to_story10", get_score("mp1", "dl_story") == 10, get_score("mp1", "dl_story"))

# ---------- 5. 黑市碎片 -> 腥红祭坛 -> 三阶段 -> 结局 -> 退出 ----------
send("scoreboard players set mp1 dl_story 12", 0.15)
send("scoreboard players set mp1 dl_story_shards 0", 0.15)
tp("douluo:slaughter_city", "-244 41 257 0 0", 1.4)
send("execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_clue]", 0.2)
send("execute at @s run kill @e[type=minecraft:text_display,tag=dl_story_name,distance=..40]", 0.2)
send("function douluo:gameplay/story/ensure_story_shards", 0.6)
shcnt = count_entities("douluo:slaughter_city", "@e[type=minecraft:item_display,tag=dl_story_clue]")
check("shards_3_entities", shcnt == 3, shcnt)
click_clue("douluo:slaughter_city", "-249 42 262 0 0")
check("shard1_score1", get_score("mp1", "dl_story_shards") == 1, get_score("mp1", "dl_story_shards"))
click_clue("douluo:slaughter_city", "-238 42 262 0 0")
click_clue("douluo:slaughter_city", "-240 42 251 0 0")
check("shards_done_3", has_tag("dl_story_shards_done") and get_score("mp1", "dl_story_shards") == 3,
      (has_tag("dl_story_shards_done"), get_score("mp1", "dl_story_shards")))

send("execute as mp1 at @s run function douluo:gameplay/storyline/start_final_boss", 1.0)
time.sleep(1.5)
d = out("data get entity mp1 Dimension", 0.4)
p_pos = out("data get entity mp1 Pos", 0.4)
check("scarlet_enter_dim", "douluo:scarlet_altar" in d, d[:120])
check("scarlet_enter_pos", "0.5d" in p_pos and "-20.0d" in p_pos, p_pos[:120])
check("scarlet_boss_fight_tag_story13", has_tag("dl_story_boss_fight") and get_score("mp1", "dl_story") == 13,
      (has_tag("dl_story_boss_fight"), get_score("mp1", "dl_story")))
markers = count_near("@e[type=minecraft:marker,tag=scarlet_altar_built,distance=..80]")
check("scarlet_arena_built_once", markers == 1, markers)
send("scoreboard players set #probe probe_obj 0", 0.15)
send("execute as mp1 at @s if block 0 -20 0 minecraft:redstone_lamp run scoreboard players set #probe probe_obj 1", 0.3)
check("scarlet_altar_center_block", get_score("#probe", "probe_obj") == 1)
boss_n = count_near("@e[type=!minecraft:player,tag=dl_story_boss,distance=..80]")
model_n = count_near("@e[type=!minecraft:player,tag=dl_story_boss_model,distance=..80]")
check("scarlet_boss_and_model", boss_n == 1 and model_n == 1, (boss_n, model_n))
hp_out = out("execute as mp1 at @s run data get entity @e[type=!minecraft:player,tag=dl_story_boss,limit=1,distance=..80] Health", 0.5)
check("scarlet_boss_hp_2400", "2400" in hp_out, hp_out[:120])
# 触发 66% / 33% 阶段
send("execute as mp1 at @s run data merge entity @e[type=!minecraft:player,tag=dl_story_boss,limit=1,distance=..80] {Health:1500.0f}", 0.4)
time.sleep(2.2)
p2ok = count_near("@e[type=!minecraft:player,tag=dl_story_boss_p2,distance=..80]") == 1
tent = count_near("@e[type=!minecraft:player,tag=dl_story_tentacle,distance=..80]")
check("scarlet_phase2_and_tentacles", p2ok and tent == 2, (p2ok, tent))
send("execute as mp1 at @s run data merge entity @e[type=!minecraft:player,tag=dl_story_boss,limit=1,distance=..80] {Health:700.0f}", 0.4)
time.sleep(2.2)
p3ok = count_near("@e[type=!minecraft:player,tag=dl_story_boss_p3,distance=..80]") == 1
check("scarlet_phase3", p3ok)
# 击杀 Boss -> final_win
send("execute as mp1 at @s run kill @e[type=!minecraft:player,tag=dl_story_boss,distance=..80]", 0.3)
time.sleep(2.2)
check("scarlet_final_win_story14", get_score("mp1", "dl_story") == 14 and not has_tag("dl_story_boss_fight"),
      (get_score("mp1", "dl_story"), has_tag("dl_story_boss_fight")))
check("scarlet_final_win_gold_reward", get_score("mp1", "dl_gold") >= 70, get_score("mp1", "dl_gold"))
# 最终选择：摧毁 + 史莱克道路 -> 结局1，传送回杀戮之都
send("scoreboard players set mp1 dl_story_path 1", 0.15)
send("scoreboard players set mp1 dl_story_final 0", 0.15)
send("execute as mp1 at @s run function douluo:gameplay/storyline/final_1", 0.8)
time.sleep(1.0)
d2 = out("data get entity mp1 Dimension", 0.4)
check("ending1_story15_end1", get_score("mp1", "dl_story") == 15 and get_score("mp1", "dl_story_end") == 1,
      (get_score("mp1", "dl_story"), get_score("mp1", "dl_story_end")))
check("ending1_back_to_slaughter", "douluo:slaughter_city" in d2, d2[:120])

# 退出腥红祭坛（story13 中途退出）
send("scoreboard players set mp1 dl_story 13", 0.15)
send("tag mp1 add dl_story_boss_fight", 0.15)
send("execute as mp1 at @s run function douluo:gameplay/storyline/scarlet/spawn_boss", 0.5)
tp("douluo:scarlet_altar", "0.5 -20 14.5 180 0", 0.8)
send("scoreboard players set mp1 dl_trigger 900", 0.25)
time.sleep(1.6)
d3 = out("data get entity mp1 Dimension", 0.4)
p3 = out("data get entity mp1 Pos", 0.4)
check("exit_scarlet_dim_slaughter", "douluo:slaughter_city" in d3, d3[:120])
check("exit_scarlet_pos", "-243" in p3 and "259" in p3, p3[:140])
check("exit_scarlet_tag_removed", not has_tag("dl_story_boss_fight"))
left = count_entities("douluo:scarlet_altar", "@e[type=!minecraft:player,tag=dl_story_boss]")
check("exit_scarlet_boss_cleared", left == 0, left)

# 二次进入不重复建造，且仍是单 Boss
send("execute as mp1 at @s run function douluo:gameplay/storyline/scarlet/enter", 1.2)
time.sleep(1.0)
markers = count_near("@e[type=minecraft:marker,tag=scarlet_altar_built,distance=..80]")
boss2 = count_near("@e[type=!minecraft:player,tag=dl_story_boss,distance=..80]")
check("scarlet_reenter_single_marker_boss", markers == 1 and boss2 == 1, (markers, boss2))

# 清理现场，回到主世界
send("execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_boss]", 0.2)
send("execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_boss_model]", 0.2)
send("execute in douluo:scarlet_altar run kill @e[type=!minecraft:player,tag=dl_story_tentacle]", 0.2)
send("tag mp1 remove dl_story_boss_fight", 0.1)
send("scoreboard players set mp1 dl_story 0", 0.1)
send("execute in minecraft:overworld run tp mp1 0 100 0 0 0", 0.6)
time.sleep(1.0)
send("tick health", 5.0)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()

OUT.write_text("\n".join(lines), encoding="utf-8")
avg = [l for l in lines if "Average tick time" in l]
print("AVG_TICK:", avg[-1] if avg else "n/a")
print("FAILURES:", failures)
print("RESULT:", "ALL_PASS" if not failures else "HAS_FAILURES")