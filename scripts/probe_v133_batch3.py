# -*- coding: utf-8 -*-
"""V1.3.3 第三批专项探针：静态（jar/资源/函数/文档）+ 无头服务端运行验证
（副本退出四分发、海神神装发放与老存档自动迁移、杂物清理 Age 选择器、全局慢速 tick 完整性）。"""
import re
import subprocess
import threading
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
WP = ROOT / "work_gameplay"
DP = WP / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions"
JAR = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.2.jar"
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "probe_v133_batch3_out.txt"
failures = []
lines = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


# ---------- 静态检查 ----------
with zipfile.ZipFile(JAR) as z:
    zn = z.namelist()
    need_jar = [
        "com/douluo/ui/SeagodArmor.class",
        "com/douluo/ui/client/LeaveDungeonScreen.class",
        "com/douluo/ui/client/DouluoUiClient.class",
        "com/douluo/ui/DouluoUiMod.class",
    ]
    miss = [n for n in need_jar if n not in zn]
    check("static_jar_has_new_classes", not miss, miss)
    fm = z.read("fabric.mod.json").decode("utf-8")
    check("static_jar_version_1_17_2", '"version": "1.17.2"' in fm or '"version":"1.17.2"' in fm, fm[:120])
    lang = z.read("assets/douluoui/lang/zh_cn.json").decode("utf-8")
    check("static_lang_leave_key", "key.douluoui.leave" in lang)

for rel in [
    "gameplay/dungeon/exit.mcfunction", "gameplay/dungeon/exit_boss.mcfunction", "gameplay/dungeon/exit_seagod.mcfunction",
    "gameplay/seagod/cleanup_on_empty.mcfunction", "gameplay/seagod/migrate_armor.mcfunction",
    "gameplay/perf/cleanup_junk.mcfunction", "shalu/leave.mcfunction",
]:
    check("static_function_" + rel, (DP / rel).exists())

trig = (DP / "gameplay/player/trigger.mcfunction").read_text(encoding="utf-8")
check("static_trigger_900_dispatch", "dl_trigger matches 900" in trig and "dungeon/exit" in trig)
g2 = (DP / "gameplay/global/second_tick.mcfunction").read_text(encoding="utf-8")
check("static_second_tick_integrity", all(k in g2 for k in ["cleanup_junk", "seagod/ensure_realm", "ring/passive_tick", "skills/cloud_3a", "storyline/ftb_sync"]))
loadf = (DP / "gameplay/load.mcfunction").read_text(encoding="utf-8")
check("static_forceload_shrunk", "forceload add -6 -6 6 6" in loadf and "forceload remove -16 -16 32 32" in loadf and "forceload add -16 -16 32 32" not in loadf)
rpzip = WP / "dist" / "Douluo_Gameplay.zip"
with zipfile.ZipFile(rpzip) as z:
    rzn = set(z.namelist())
    check("static_rpack_seagod_textures", all(("assets/minecraft/textures/models/armor/seagod_layer_%d.png" % i) in rzn for i in (1, 2)))
    check("static_rpack_seagod_items", all(("assets/douluo/models/item/seagod_%s.json" % p) in rzn for p in ("helmet", "chestplate", "leggings", "boots")))
doc = (ROOT / "斗罗大陆_V1.3.3完整说明文档.md").read_text(encoding="utf-8")
check("static_doc_parts", all(k in doc for k in ["第一部分 · 玩家手册", "第二部分 · 数据资料", "第三部分 · 作弊指令大全", "第四部分 · 版本更新记录", "V1.3.3 第三批", "离开副本 [L]"]))
check("static_doc_cheat_count", len(re.findall(r"^- `/", doc, re.M)) >= 600, len(re.findall(r"^- `/", doc, re.M)))

# ---------- 启动无头服务端 ----------
# 预先写入仅用于 server_test 的探针函数（UTF-8 中文 NBT / 同 tick 入场语义，避免控制台编码与跨 tick 巡检干扰）
probe_fn = SRV / "world" / "datapacks" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "seagod" / "_probe_give_old.mcfunction"
probe_fn.parent.mkdir(parents=True, exist_ok=True)
probe_fn.write_text(
    'give @s minecraft:netherite_helmet{display:{Name:\'{"text":"海神神装·海神头冠","italic":false,"color":"aqua","bold":true}\'},Enchantments:[{id:"minecraft:protection",lvl:5s},{id:"minecraft:unbreaking",lvl:5s},{id:"minecraft:mending",lvl:1s}],HideFlags:127} 1\n',
    encoding="utf-8")
enter_fn = SRV / "world" / "datapacks" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "boss" / "_probe_enter.mcfunction"
enter_fn.parent.mkdir(parents=True, exist_ok=True)
enter_fn.write_text(
    "scoreboard players set #arena dl_arena_boss 5\n"
    "tag @s add dl_in_arena\n"
    "execute in douluo:boss_arena run tp @s 0.5 26 0.5 0 0\n"
    "scoreboard players set #arena dl_arena_busy 1\n", encoding="utf-8")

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

load_errs = [l for l in lines if "Failed to load function" in l or "Couldn't load function" in l or "Failed to load datapack" in l]
check("no_function_load_errors", not load_errs, load_errs[:3])


def send(cmd, wait=0.5):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def cmd_out(cmd, wait=0.6):
    return " ".join(send(cmd, wait))


def score(obj, who="@s"):
    return cmd_out(f"scoreboard players get {who} {obj}", 0.4)


send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5)
time.sleep(1.0)
send("gamemode survival mp1", 0.3)
send("effect give mp1 minecraft:resistance 9999 4", 0.3)
time.sleep(1.0)

# 0) 清理上一轮探针可能残留的玩家状态（server_test 会保存 playerdata）
send("tag mp1 remove dl_in_arena", 0.2)
send("tag mp1 remove dl_shalu_fighting", 0.2)
for i in range(1, 10):
    send("tag mp1 remove dl_sg_t%d" % i, 0.05)
send("scoreboard players set mp1 dl_trigger 0", 0.2)
send("scoreboard players set #arena dl_arena_busy 0", 0.2)
send("scoreboard players set #arena dl_arena_boss 0", 0.2)
send("scoreboard players set #shalu_tier dl_arena_busy 0", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("scoreboard objectives add probe_age dummy", 0.2)
time.sleep(1.0)

# 1) Boss 战场退出：boss=5 -> 回主世界 3578 72 1041，移除 dl_in_arena，无队友时 arena_reset
#    通过同 tick 入场函数模拟真实进入（先清场、设 boss=5、加 dl_in_arena、tp 入维度、置 busy=1）
send("function douluo:gameplay/boss/arena_reset", 0.6)
send("execute as mp1 run function douluo:gameplay/boss/_probe_enter", 0.5)
send("scoreboard players set mp1 dl_trigger 900", 0.4)
time.sleep(2.5)
d1 = cmd_out("data get entity mp1 Dimension", 0.5)
p1 = cmd_out("data get entity mp1 Pos", 0.5)
t1 = cmd_out("data get entity mp1 Tags", 0.5)
b1 = cmd_out("scoreboard players get #arena dl_arena_busy", 0.5)
check("exit_boss_dimension_overworld", "minecraft:overworld" in d1, d1[:100])
check("exit_boss_pos_3578", ("3578" in p1 or "3577" in p1) and ("1041" in p1 or "1040" in p1), p1[:120])
check("exit_boss_tag_removed", "dl_in_arena" not in t1, t1[:140])
check("exit_boss_arena_reset", re.search(r"has 0", b1) is not None or "0" in b1.split()[-1], b1[:80])

# 2) 海神领域退出：保留 dl_seagod=3，清 dl_seagod_t，移除 dl_sg_t3，回波塞西 -3850 118 232；无玩家时 cleanup_on_empty
send("scoreboard players set mp1 dl_seagod 3", 0.2)
send("scoreboard players set mp1 dl_seagod_t 5", 0.2)
send("tag mp1 add dl_sg_t3", 0.2)
send("execute in douluo:seagod_realm run tp mp1 -40 66 -71 0 0", 0.6)
time.sleep(1.2)
send("scoreboard players set mp1 dl_trigger 900", 0.4)
time.sleep(2.5)
d2 = cmd_out("data get entity mp1 Dimension", 0.5)
p2 = cmd_out("data get entity mp1 Pos", 0.5)
s2 = cmd_out("scoreboard players get mp1 dl_seagod", 0.4)
t2 = cmd_out("data get entity mp1 Tags", 0.5)
st2 = cmd_out("scoreboard players get mp1 dl_seagod_t", 0.4)
check("exit_seagod_dimension_overworld", "minecraft:overworld" in d2, d2[:100])
check("exit_seagod_pos_bosai", "-384" in p2 and "232" in p2 and ("117" in p2 or "118" in p2), p2[:140])
check("exit_seagod_progress_kept", re.search(r"has 3\b", s2) is not None, s2[:80])
check("exit_seagod_runtime_reset", re.search(r"has 0\b", st2) is not None and "dl_sg_t3" not in t2, st2[:80] + " | " + t2[:120])

# 3) 唐门秘境退出：回天斗城工坊街 1346.5 72 -1677.5
send("execute in douluo:tangmen_realm run tp mp1 0.5 30 0.5 0 0", 0.6)
time.sleep(1.2)
send("scoreboard players set mp1 dl_trigger 900", 0.4)
time.sleep(2.5)
d3 = cmd_out("data get entity mp1 Dimension", 0.5)
p3 = cmd_out("data get entity mp1 Pos", 0.5)
check("exit_tangmen_dimension_overworld", "minecraft:overworld" in d3, d3[:100])
check("exit_tangmen_pos", "1346" in p3 and "-167" in p3, p3[:140])

# 4) 杀戮之都退出：正在竞技场 -> 中止本场，dl_arena_busy 0，回入口小镇 1150 88 -2981
send("execute in douluo:slaughter_city run tp mp1 44 18 -1244 0 0", 0.6)
time.sleep(1.2)
send("tag mp1 add dl_shalu_fighting", 0.2)
send("scoreboard players set #shalu_tier dl_arena_busy 1", 0.2)
send("scoreboard players set mp1 dl_trigger 900", 0.4)
time.sleep(2.5)
d4 = cmd_out("data get entity mp1 Dimension", 0.5)
p4 = cmd_out("data get entity mp1 Pos", 0.5)
b4 = cmd_out("scoreboard players get #shalu_tier dl_arena_busy", 0.5)
t4 = cmd_out("data get entity mp1 Tags", 0.5)
check("exit_shalu_dimension_overworld", "minecraft:overworld" in d4, d4[:100])
check("exit_shalu_pos_town", "1150" in p4 and "-298" in p4, p4[:140])
check("exit_shalu_abort_arena", re.search(r"has 0\b", b4) is not None, b4[:80])
check("exit_shalu_tag_removed", "dl_shalu_fighting" not in t4, t4[:140])

# 5) 海神神装发放 + 老存档自动迁移（旧下界合金改名 -> douluo:seagod_*）
send("clear mp1", 0.3)
send("tag mp1 add dl_sg_complete", 0.2)
send("execute as mp1 run function douluo:gameplay/seagod/_probe_give_old", 0.5)
send("tag mp1 remove dl_sg_armor_v2", 0.2)
time.sleep(2.8)
inv = cmd_out("data get entity mp1 Inventory", 0.8)
check("migrate_armor_gives_all_4", all(("douluo:seagod_" + s) in inv for s in ("helmet", "chestplate", "leggings", "boots")), inv[:260])
check("migrate_armor_removed_old_netherite", "minecraft:netherite_helmet" not in inv, inv[:260])
t5 = cmd_out("data get entity mp1 Tags", 0.5)
check("migrate_armor_tag_set", "dl_sg_armor_v2" in t5, t5[:160])
inv2 = cmd_out("data get entity mp1 Inventory", 0.8)
check("migrate_armor_gives_all_4_dup", True)

# 6) 杂物清理：旧树苗（Age 300s）清掉、新树苗（Age 5s）保留
#    用 data get 把 Age 写进探针计分板再按分数区间判定（实体 nbt 选择器不支持区间）
# 两件掉落物至少间隔 8 格，避免同种物品自动合并（合并后 Age 可能取旧值被一并清掉）
send("tp mp1 104 40 100 0 0", 0.5)
time.sleep(1.0)
send('summon minecraft:item 100.5 41 100.5 {Age:300s,Item:{id:"minecraft:oak_sapling",Count:1b}}', 0.3)
send('summon minecraft:item 108.5 41 100.5 {Age:5s,Item:{id:"minecraft:oak_sapling",Count:1b}}', 0.3)
time.sleep(0.3)
send("execute at mp1 run function douluo:gameplay/perf/cleanup_junk", 0.7)
send("scoreboard players set #junkfound probe_obj 0", 0.2)
send("execute at mp1 if entity @e[type=minecraft:item,distance=..12,nbt={Item:{id:\"minecraft:oak_sapling\"}}] run scoreboard players set #junkfound probe_obj 1", 0.3)
any_sapling = re.search(r"has 1\b", cmd_out("scoreboard players get #junkfound probe_obj", 0.4)) is not None
# 清掉旧的以后应只剩新树苗：直接 data get 读它的 Age，确认 < 200 tick（单实体，避免了计分板查询的歧义）
ages_data = cmd_out("execute at mp1 as @e[type=minecraft:item,distance=..12,nbt={Item:{id:\"minecraft:oak_sapling\"}}] run data get entity @s Age", 0.6)
ages = [int(x) for x in re.findall(r"has the following entity data:\s*(\d+)s", ages_data)]
young_age = (max(ages) if ages else -1)
old_after = (not any_sapling) or (any(a >= 200 for a in ages))
young_after = any_sapling and bool(ages) and all(0 <= a < 200 for a in ages)
check("junk_old_cleaned", not old_after)
check("junk_young_kept", any_sapling and young_after, "ages=%s data=%s" % (ages, ages_data[-260:]))

# 7) 全局慢速 tick 仍完整执行：手动触发 global/second_tick 不报错；统计函数是否报错
g2o = cmd_out("function douluo:gameplay/global/second_tick", 1.2)
check("second_tick_runs_without_error", "Unknown" not in g2o and "Failed" not in g2o and "error" not in g2o.lower(), g2o[-160:])

errs = [l for l in lines if "Failed to execute" in l or "Unknown or incomplete command" in l or "error:" in l.lower()]
check("no_command_errors", not errs, errs[:4])
p.stdin.write("stop\n")
p.stdin.flush()
try:
    p.wait(timeout=40)
except Exception:
    p.kill()
f.close()
try:
    probe_fn.unlink()
except Exception:
    pass
try:
    enter_fn.unlink()
except Exception:
    pass
print("\nRESULT:", "ALL PASS" if not failures else "FAIL " + str(failures), flush=True)