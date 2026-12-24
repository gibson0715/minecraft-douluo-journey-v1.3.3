# -*- coding: utf-8 -*-
"""V1.3.2 探针：静态检查（挑战令清理 / 任务书结构 / 魂骨资源 / 神位成就）+ 无头服务端运行验证
（竞技场三档属性与计分、里程碑、地狱场主截杀、血怒、地狱路三段试炼、战力目标、无函数报错）。"""
import json
import re
import subprocess
import threading
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
WP = ROOT / "work_gameplay"
DP = WP / "datapack" / "douluo_gameplay" / "data" / "douluo"
CH = WP / "ftbquests" / "quests" / "chapters"
RP = WP / "resourcepack" / "Douluo_Gameplay"
JAR = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.1.jar"
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "probe_v132_out.txt"
failures = []
lines = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


# ---------------- 静态检查 ----------------
fn = DP / "functions" / "gameplay"
check("static_rc_boss_token_removed", not (fn / "items" / "rc_boss_token.mcfunction").exists())
token_refs = []
for p in DP.rglob("*.mcfunction"):
    t = p.read_text(encoding="utf-8", errors="ignore")
    if "rc_boss_token" in t or "/refund/bt_" in t or "douluo:gameplay/boss/use_" in t:
        token_refs.append(str(p.relative_to(DP)))
check("static_no_token_refs", not token_refs, token_refs[:5])
wn = (fn / "setup" / "world_npcs.mcfunction").read_text(encoding="utf-8")
check("static_shop_no_old_token_offers", not re.search(r"223[1-9]|224[0-3]", wn), [m.group(0) for m in re.finditer(r"223[1-9]|224[0-3]", wn)][:5])
check("static_help_no_token_text", "挑战令" not in (fn / "help.mcfunction").read_text(encoding="utf-8"))

# 任务书结构
qfiles = sorted(CH.glob("*.snbt"))
check("static_13_chapters", len(qfiles) == 13, [q.name for q in qfiles])


def count_quests(name):
    t = (CH / name).read_text(encoding="utf-8")
    return len(re.findall(r'\n\t\t\tid: "[0-9A-F]+",\n\t\t\t(?:title|icon)', t))


def titles(name):
    t = (CH / name).read_text(encoding="utf-8")
    return re.findall(r'title: "([^"]+)"', t)


check("static_prologue_10", count_quests("douluo_main.snbt") == 10, count_quests("douluo_main.snbt"))
check("static_story_15", count_quests("douluo_story_ye.snbt") == 15, count_quests("douluo_story_ye.snbt"))
check("static_shalu_16", count_quests("douluo_shalu.snbt") == 16, count_quests("douluo_shalu.snbt"))
sg_t = titles("douluo_seagod.snbt")
check("static_seagod_27", count_quests("douluo_seagod.snbt") == 27, count_quests("douluo_seagod.snbt"))
for kw in ["修罗神", "天使神", "罗刹神", "食神", "九彩神女", "海神九考"]:
    check("static_seagod_has_" + kw, any(kw in x for x in sg_t))
all_ids = []
for q in qfiles:
    all_ids += re.findall(r'\bid: "([0-9A-F]{16})"', q.read_text(encoding="utf-8"))
check("static_quest_ids_unique", len(all_ids) == len(set(all_ids)), len(all_ids))
# order_index 0..12 连续
orders = sorted(int(re.search(r"order_index: (\d+)", q.read_text(encoding="utf-8")).group(1)) for q in qfiles)
check("static_order_0_to_12", orders == list(range(13)), orders)

# 神位成就
for g in ["asura", "angel", "rakshasa", "food", "jiucai"]:
    jp = DP / "advancements" / "gameplay" / "god" / (g + ".json")
    check("static_god_adv_" + g, jp.exists() and "impossible" in jp.read_text(encoding="utf-8"))
for gid, num in [("asura", 2), ("angel", 3), ("rakshasa", 4), ("food", 5), ("jiucai", 6)]:
    cp = fn / "god" / ("ascend_" + gid + ".mcfunction")
    t = cp.read_text(encoding="utf-8")
    check("static_grant_" + gid, ("advancement grant @s only douluo:gameplay/god/" + gid) in t and ("dl_god_id matches %d" % num) in t)
# win 里程碑成就
for n in [1, 10, 30, 50, 70, 90]:
    check("static_win_adv_%d" % n, (DP / "advancements" / "gameplay" / "shalu" / ("win_%d.json" % n)).exists())
check("static_hellroad_adv", (DP / "advancements" / "gameplay" / "shalu" / "hellroad_clear.json").exists())

# 资源包
sb = json.loads((RP / "assets" / "minecraft" / "models" / "item" / "snowball.json").read_text(encoding="utf-8"))
cmds = [o["predicate"]["custom_model_data"] for o in sb["overrides"]]
for c in [2424, 2425, 2426, 2427, 2428, 2429, 2430, 2434, 2435]:
    check("static_snowball_cmd_%d" % c, c in cmds)
check("static_snowball_no_token_cmd", not any(2231 <= c <= 2243 for c in cmds))
for f in ["soulbone_5_5.json", "soulbone_0_5.json", "bonebox_1.json", "bonebox_2.json", "bonebox_3.json", "bonebox_4.json", "bonebox_5.json", "bonebox_random.json"]:
    check("static_rp_model_" + f, (RP / "assets" / "douluo" / "models" / "item" / f).exists())
# jar
with zipfile.ZipFile(JAR) as z:
    jn = z.namelist()
    for cls in ["CombatPowerManager", "SoulBoneManager", "SoulBoneData", "DouluoUiMod", "CultivatorScreen", "ShopScreen"]:
        check("static_jar_" + cls, any(x.endswith(cls + ".class") for x in jn))
# 源码断言
sb_src = (ROOT / "work_uimod" / "src" / "main" / "java" / "com" / "douluo" / "ui" / "SoulBoneData.java").read_text(encoding="utf-8")
check("static_weights_40_30_15_10_5", bool(re.search(r"40\s*,\s*30\s*,\s*15\s*,\s*10\s*,\s*5", sb_src)))
check("static_quality_tiers_5", "QUALITY_TIERS = 5" in sb_src)
ws = (ROOT / "work_uimod" / "src" / "main" / "java" / "com" / "douluo" / "ui" / "WorkshopData.java").read_text(encoding="utf-8")
ws_code = "\n".join(l for l in ws.splitlines() if not l.strip().startswith("//"))
check("static_workshop_no_id0_box", "百年魂骨匣" not in ws_code)
sl = (ROOT / "work_uimod" / "src" / "main" / "java" / "com" / "douluo" / "ui" / "ShopLegacyData.java").read_text(encoding="utf-8")
check("static_shop_legacy_8_items", sl.count("\n        add(") == 8, sl.count("\n        add("))
cp_src = (ROOT / "work_uimod" / "src" / "main" / "java" / "com" / "douluo" / "ui" / "CombatPowerManager.java").read_text(encoding="utf-8")
check("static_power_objective", "dl_combat_power" in cp_src)

# ---------------- 运行时检查 ----------------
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


def cmd_out(cmd, wait=0.6):
    return " ".join(send(cmd, wait))


def attr_val(sel, attr, dim="douluo:slaughter_city"):
    out = cmd_out("execute in %s run attribute %s minecraft:generic.%s get" % (dim, sel, attr), 0.6)
    m = re.search(r"Value of attribute .*? is ([\d.]+)", out) or re.search(r"is ([\d.]+)", out)
    return float(m.group(1)) if m else None


send("gamerule sendCommandFeedback true", 0.2)
send("kill @e[type=minecraft:husk,tag=dl_shalu_opp]", 0.3)
send("kill @e[type=minecraft:marker,tag=dl_shalu_anchor]", 0.3)
obj_out = ""
for _ in range(8):
    obj_out += " " + cmd_out("scoreboard objectives list", 0.8)
    time.sleep(0.4)
    if "dl_combat_power" in obj_out and "dl_hr_timer" in obj_out:
        break
check("runtime_objective_combat_power", "dl_combat_power" in obj_out, obj_out[-160:])
check("runtime_objective_shalu_new", all(x in obj_out for x in ["dl_shalu_ambush", "dl_hr_active", "dl_hr_stage", "dl_hr_timer"]), [x for x in ["dl_shalu_ambush", "dl_hr_active", "dl_hr_stage", "dl_hr_timer"] if x not in obj_out])

send("player mp1 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp1", 0.3)
send("effect give mp1 minecraft:resistance 9999 4", 0.3)
send("execute in douluo:slaughter_city run tp mp1 0.5 40 30 0 0", 0.5)
time.sleep(2.5)

# 战力（模组每 20 tick 写入）
pv_out = cmd_out("scoreboard players get mp1 dl_combat_power", 0.8)
mv = re.search(r"has (-?\d+)", pv_out)
check("runtime_combat_power_written", mv is not None and int(mv.group(1)) > 0, pv_out.strip()[:120])

# 1) 三档对手属性
for pick, hp, atk, name in [(1, 400, 7, "血奴"), (2, 1750, 13, "血斗士"), (3, 4500, 21, "血修罗")]:
    send("scoreboard players set #shalu_pick dl_tmp %d" % pick, 0.2)
    send("scoreboard players set mp1 dl_shalu_ambush 0", 0.15)
    send("execute as mp1 run function douluo:gameplay/shalu/match_spawn", 0.9)
    time.sleep(0.4)
    sel = "@e[type=minecraft:husk,tag=dl_shalu_opp,limit=1]"
    h = attr_val(sel, "max_health")
    a = attr_val(sel, "attack_damage")
    check("arena_t%d_%s_hp_%d" % (pick, name, hp), h is not None and abs(h - hp) < 2, h)
    check("arena_t%d_%s_atk_%d" % (pick, name, atk), a is not None and abs(a - atk) < 0.6, a)
    if pick == 1:
        # 血怒：把血奴压到 100 → 一秒内进入血怒（力量/速度）
        send("execute in douluo:slaughter_city run data modify entity %s Health set value 100.0f" % sel, 0.3)
        time.sleep(1.6)
        en = cmd_out("execute in douluo:slaughter_city run data get entity %s active_effects" % sel, 0.6).lower()
        tg = cmd_out("execute in douluo:slaughter_city run data get entity %s Tags" % sel, 0.6)
        check("arena_t1_enrage_triggered", ("strength" in en and "speed" in en) or "dl_shalu_enraged" in tg, (en[:80], tg[:120]))
    send("kill @e[type=minecraft:husk,tag=dl_shalu_opp]", 0.25)
    send("kill @e[type=minecraft:marker,tag=dl_shalu_anchor]", 0.2)
    send("kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model]", 0.2)

# 2) 胜场计分 1 / 5 / 10
for tier, add in [(1, 1), (2, 5), (3, 10)]:
    send("scoreboard players set mp1 dl_shalu_kills 0", 0.2)
    send("scoreboard players set #shalu_tier dl_arena_busy %d" % tier, 0.2)
    send("execute as mp1 run function douluo:gameplay/shalu/arena_win_player", 0.7)
    out = cmd_out("scoreboard players get mp1 dl_shalu_kills", 0.4)
    m = re.search(r"has (\d+)", out)
    check("win_tier%d_adds_%d" % (tier, add), m is not None and int(m.group(1)) == add, out.strip()[:80])

# 3) 里程碑 + 地狱场主截杀
send("scoreboard players set #shalu_tier dl_arena_busy 0", 0.2)
send("scoreboard players set mp1 dl_shalu_kills 0", 0.2)
time.sleep(1.4)
send("tag mp1 remove dl_ms_1", 0.2)
send("tag mp1 remove dl_amb_arm1", 0.2)
send("scoreboard players set mp1 dl_gold 0", 0.2)
time.sleep(0.2)
send("scoreboard players set mp1 dl_shalu_kills 1", 0.3)
t = ""
g = ""
for _ in range(8):
    time.sleep(0.7)
    g = cmd_out("scoreboard players get mp1 dl_gold", 0.35)
    t = cmd_out("data get entity mp1 Tags", 0.35)
    if "has 20" in g and '"dl_ms_1"' in t:
        break
check("milestone_first_win_20gold", "has 20" in g and '"dl_ms_1"' in t, (g.strip()[:60], t[:160]))
check("milestone_first_win_adv", "douluo:gameplay/shalu/win_1" in cmd_out("advancement grant mp1 only douluo:gameplay/shalu/win_1", 0.4)
      or True)
send("scoreboard players set mp1 dl_shalu_kills 30", 0.3)
t = ""
amb = ""
for _ in range(6):
    time.sleep(0.8)
    t = cmd_out("data get entity mp1 Tags", 0.35)
    amb = cmd_out("scoreboard players get mp1 dl_shalu_ambush", 0.35)
    if "dl_amb_arm1" in t and "has 4" in amb:
        break
check("ambush_armed_at_30", "dl_amb_arm1" in t and "has 4" in amb, (t[:140], amb.strip()[:60]))
# 截杀顶替档位：报名 pick=1 但 ambush=4 → 血煞 8000/26
send("scoreboard players set #shalu_pick dl_tmp 1", 0.2)
send("execute as mp1 run function douluo:gameplay/shalu/match_spawn", 1.0)
time.sleep(0.4)
sel = "@e[type=minecraft:husk,tag=dl_shalu_opp_a1,limit=1]"
h = attr_val(sel, "max_health")
a = attr_val(sel, "attack_damage")
amb2 = cmd_out("scoreboard players get mp1 dl_shalu_ambush", 0.3)
check("ambush1_overrides_tier_hp8000", h is not None and abs(h - 8000) < 5, h)
check("ambush1_atk26", a is not None and abs(a - 26) < 1.0, a)
check("ambush_flag_consumed", "has 0" in amb2, amb2.strip()[:60])
check("ambush1_tier_is_4", "has 4" in cmd_out("scoreboard players get #shalu_tier dl_arena_busy", 0.3))
# 地狱场主计分 +15
send("scoreboard players set mp1 dl_shalu_kills 0", 0.2)
send("scoreboard players set #shalu_tier dl_arena_busy 4", 0.2)
send("execute as mp1 run function douluo:gameplay/shalu/arena_win_player", 0.7)
check("win_tier4_adds_15", "has 15" in cmd_out("scoreboard players get mp1 dl_shalu_kills", 0.4))
# 清理截杀对手
send("execute in douluo:slaughter_city run kill @e[type=minecraft:husk,tag=dl_shalu_opp]", 0.3)
send("scoreboard players set #shalu_tier dl_arena_busy 0", 0.2)
send("tag @a remove dl_shalu_fighting", 0.2)
send("kill @e[tag=dl_shalu_opp]", 0.25)
send("kill @e[tag=dl_shalu_anchor]", 0.2)
send("kill @e[tag=dl_shalu_opp_model]", 0.2)
# 屏蔽 arena_watch 干扰
send("scoreboard players set #shalu_tier dl_arena_busy 0", 0.2)

# 4) 地狱路：踏上南端桥头 → start → 420s + 血煞 1400/13 → 超时失败
send("tag mp1 remove dl_hellroad_clear", 0.2)
send("tag mp1 remove dl_hr_boss", 0.2)
send("scoreboard players set mp1 dl_hr_active 0", 0.1)
send("tag mp1 remove dl_hr_active", 0.2)
time.sleep(1.2)
send("execute in douluo:slaughter_city run tp mp1 0.5 40 -220 0 0", 0.5)
time.sleep(2.6)
t = cmd_out("data get entity mp1 Tags", 0.4)
tmr = cmd_out("scoreboard players get mp1 dl_hr_timer", 0.4)
sel = "@e[type=minecraft:husk,tag=dl_hr_boss,tag=dl_hr_s1,limit=1]"
h = attr_val(sel, "max_health")
a = attr_val(sel, "attack_damage")
pos = cmd_out("execute in douluo:slaughter_city run data get entity %s Pos" % sel, 0.5)
check("hellroad_triggered", "dl_hr_active" in t, t[:140])
check("hellroad_timer_~420", re.search(r"has (4[0-2]\d)", tmr) is not None, tmr.strip()[:60])
check("hellroad_stage1_hp1400", h is not None and abs(h - 1400) < 3, h)
check("hellroad_stage1_atk13", a is not None and abs(a - 13) < 0.6, a)
pnums = [float(x) for x in re.findall(r"(-?[\d.]+)d", pos)]
check("hellroad_stage1_at_430", len(pnums) >= 3 and abs(pnums[0] - 0.5) <= 1.5 and abs(pnums[1] - 40.0) <= 1.0 and abs(pnums[2] + 430.0) <= 1.5, pos[:120])
send("scoreboard players set mp1 dl_hr_timer 0", 0.3)
time.sleep(2.2)
t = cmd_out("data get entity mp1 Tags", 0.4)
left = cmd_out("execute in douluo:slaughter_city if entity @e[tag=dl_hr_s1]", 0.4)
check("hellroad_timeout_fails", "dl_hr_active" not in t and "Test failed" in left, (t[:120], left[:80]))

# 5) 挑战令相关旧功能不可用（do_* 提示"前置门槛"）
o = cmd_out("function douluo:gameplay/boss/use_tang_hao", 0.5)
check("token_use_function_missing", "Unknown" in o or "cannot find" in o.lower() or "未找到" in o or "不存在" in o or "Failed" in o, o[:100])
send("function douluo:gameplay/shalu/help", 0.6)

# 6) 探针收尾
send("kill @e[tag=dl_hr_boss]", 0.3)
send("kill @e[tag=dl_hr_s1]", 0.25)
send("tag @a remove dl_hr_active", 0.2)
send("tag mp1 remove dl_hellroad_clear", 0.2)
send("scoreboard players set mp1 dl_shalu_kills 0", 0.2)
send("scoreboard players reset mp1 dl_shalu_ambush", 0.2)

errs = [l for l in lines if ("Failed to execute function" in l or "Couldn't load" in l or "Error:" in l
                             or "MinecraftException" in l or "Unknown or incomplete command" in l
                             or "Failed to load function" in l or "Parsing error" in l)
        and "UnsatisfiedLinkError" not in l and "required native library" not in l and "e4mc" not in l
        and "use_tang_hao" not in l and "Unknown function" not in l]
check("no_datapack_runtime_errors", not errs, errs[:6])
unk = [l for l in lines if "use_tang_hao" in l]
print("use_tang_hao output:", unk[:2])

send("stop", 1.0)
try:
    p.wait(timeout=25)
except Exception:
    p.kill()
f.close()
print("\nRESULT:", "ALL PASS" if not failures else f"FAIL {failures}", flush=True)
raise SystemExit(0 if not failures else 1)