# -*- coding: utf-8 -*-
"""V1.4.1 Atelier 修复批探针：1A 自愈/幂等 + 7B 药圃端到端（种→调温→等待成熟→收获→订单→图鉴）。"""
import re, subprocess, threading, time
from pathlib import Path
WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v141_atelier_fixes_out.txt"
lines, failures = [], []
NAME = "mpv143"; P = "@a[tag=probe_q]"
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:240]) if detail else ""), flush=True)
    if not cond: failures.append(name)
p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
threading.Thread(target=lambda: [lines.append(l.rstrip("\n")) for l in p.stdout], daemon=True).start()
t0 = time.time()
while time.time() - t0 < 260 and not any("Done (" in l for l in lines): time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time()-t0,1))
time.sleep(5.0)
def send(cmd, wait=0.4):
    i = len(lines); p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait); return lines[i:]
def out(cmd, wait=0.5): return "\n".join(send(cmd, wait))
def score(obj):
    s = out(f"execute as {P} run scoreboard players get @s {obj}", 0.35)
    m = re.search(r"has (-?\d+)", s); return int(m.group(1)) if m else None
def inv():
    s = out("data get entity @a[tag=probe_q,limit=1] Inventory", 0.5)
    m = re.search(r"entity data: (\[.*\])", s)
    return m.group(1) if m else s
def cmd_count(blob, cmd):
    n = 0
    for chunk in blob.split("{Slot:"):
        if f"CustomModelData: {cmd}," in chunk or f"CustomModelData: {cmd}" in chunk:
            m = re.search(r"Count: (\d+)b", chunk)
            if m: n += int(m.group(1))
    return n
send("gamerule sendCommandFeedback true", 0.2)
send("kill MP6", 0.3)
send("fill -4 -61 -4 4 -61 4 minecraft:stone", 0.4)
send("fill -4 -60 -4 4 -60 4 minecraft:air", 0.3)
send(f"player {NAME} spawn", 2.5); time.sleep(0.6)
send(f"tag {NAME} add probe_q", 0.3)
send(f"gamemode survival {P}", 0.2)
send(f"clear {P}", 0.3)
check("fake_player_ready", "Test passed" in out(f"execute if entity {P}", 0.4))
# 1A 自愈 + 幂等
send(f"tag {P} add dl_possessing", 0.2)
send(f"tag {P} remove dl_wuhun_on", 0.2)
send("function douluo:gameplay/wuhun/tick", 0.7)
tg = out("data get entity @a[tag=probe_q,limit=1] Tags", 0.4)
check("1A_self_heal_possessing", "dl_possessing" not in tg, tg[-120:])
r = out(f"execute as {P} run function douluo:gameplay/wuhun/off", 0.4)
r += out(f"execute as {P} run function douluo:gameplay/wuhun/off", 0.4)
check("1A_off_idempotent_no_error", "Failed" not in r and "error" not in r.lower(), r[-100:])
# 7B 首次菜单：送 6 灵种 + 玉简
send(f"execute as {P} run douluo_herb menu", 1.2)
b0 = inv()
check("7B_menu_gives_seed", cmd_count(b0, 2343) == 6, cmd_count(b0, 2343))
check("7B_menu_gives_tablet", cmd_count(b0, 2340) == 1, cmd_count(b0, 2340))
# 7B 播种普通药草到冰田 0（先降温使温度 26 → 生长 30 秒）
send(f"give {NAME} minecraft:snowball{{CustomModelData:2335}} 3", 0.4)
send(f"execute as {P} run douluo_herb temp ice", 0.5)
send(f"execute as {P} run douluo_herb temp ice", 0.5)
send(f"execute as {P} run douluo_herb plant 0 1", 0.8)
b1 = inv()
check("7B_plant_consumes_seed", cmd_count(b1, 2343) == 5, cmd_count(b1, 2343))
check("7B_temp_consumes_yinye", cmd_count(b1, 2335) == 1, cmd_count(b1, 2335))
# 等 32 秒成熟后收获
print("waiting 32s for crop...", flush=True)
time.sleep(32.0)
send(f"execute as {P} run douluo_herb harvest all", 0.9)
b2 = inv()
check("7B_harvest_common", cmd_count(b2, 2330) >= 2, cmd_count(b2, 2330))
# 订单：今天是模板 2 → 每日1 需要普通药草 ×10
send(f"give {NAME} minecraft:snowball{{CustomModelData:2330}} 12", 0.4)
gold0 = score("dl_gold") or 0
send(f"execute as {P} run douluo_herb deliver daily1", 0.9)
gold1 = score("dl_gold") or 0
check("7B_daily_order_ok", gold1 == gold0 + 35, (gold0, gold1))
b3 = inv()
check("7B_daily_reward_yinye", cmd_count(b3, 2335) == 2, cmd_count(b3, 2335))
# 重复领取应被拒绝（金币不再变化）
send(f"execute as {P} run douluo_herb deliver daily1", 0.8)
check("7B_daily_order_once", (score("dl_gold") or 0) == gold1, score("dl_gold"))
# 图鉴 / 杂交条件校验（未调回 50 时 cross 应拒绝，无副作用）
send(f"give {NAME} minecraft:snowball{{CustomModelData:2331}} 1", 0.3)
send(f"give {NAME} minecraft:snowball{{CustomModelData:2332}} 1", 0.3)
send(f"execute as {P} run douluo_herb plant 1 2", 0.4)
send(f"execute as {P} run douluo_herb plant 3 3", 0.4)
send(f"execute as {P} run douluo_herb temp balance", 0.5)
# 不等待成熟，直接看能否正确拒绝（两块都未成熟）且不产出双生莲
send(f"execute as {P} run douluo_herb cross 1 3", 0.5)
b4 = inv()
check("7B_cross_rejects_unripe", cmd_count(b4, 2341) == 0, cmd_count(b4, 2341))
# 数据包新函数无加载错误
bad = [l for l in lines if "Failed to load function" in l and any(k in l for k in ("wuhun/off","wuhun/tick","tangmen/talk_dugu","reward_garden_first","realm_up"))]
check("datapack_new_functions_loaded", not bad, bad[:2])
# 3A 旧 Boss 模型 summon 行清零
hits = 0
for fp in (SRV / "world/datapacks/douluo_gameplay/data/douluo/functions").rglob("*.mcfunction"):
    for ln in fp.read_text(encoding="utf-8").splitlines():
        if "summon minecraft:item_display" in ln and "dl_boss_model" in ln: hits += 1
check("3A_old_boss_model_summon_removed", hits == 0, hits)
# 3A-story：13 个剧情 Boss 旧 item_display 模型不再被任何函数重建，且 ensure 会清掉残留
STORY_KEYS = ("bi_dong","tang_san","tang_hao","bo_sai_xi","hu_lie_na","xie_yue","yan",
              "gu_rong","tang_chen","titan_ape","azure_bull_python","ice_scorpion","deep_sea_whale")
story_hits = 0
for fp in (SRV / "world/datapacks/douluo_gameplay/data/douluo/functions").rglob("*.mcfunction"):
    for ln in fp.read_text(encoding="utf-8").splitlines():
        if "summon minecraft:item_display" in ln and any(f"dl_story_model_{k}" in ln for k in STORY_KEYS):
            story_hits += 1
check("3A_story_old_model_summon_removed", story_hits == 0, story_hits)
send('execute in minecraft:overworld run summon minecraft:item_display 1984 83 422 {Tags:["dl_story_model","dl_story_model_titan_ape","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:4001}}}', 0.5)
send('execute in minecraft:overworld run summon minecraft:marker 1984 75 422 {Tags:["dl_story_npc","dl_story_titan_ape","dl_v15"]}', 0.4)
send("function douluo:gameplay/story/ensure_titan_ape", 0.8)
old_left = out('execute if entity @e[type=minecraft:item_display,tag=dl_story_model_titan_ape]', 0.4)
mark_left = out('execute if entity @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=dl_story_npc]', 0.4)
check("3A_story_ensure_kills_legacy_display", "Test passed" not in old_left and "Test passed" in mark_left, (old_left[-80:], mark_left[-80:]))
send(f"player {NAME} kill", 0.4)
send("stop", 2.0)
try: p.wait(timeout=30)
except Exception: p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
print("FAILURES:", failures if failures else "NONE")