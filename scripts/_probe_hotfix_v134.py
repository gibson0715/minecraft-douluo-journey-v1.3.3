# -*- coding: utf-8 -*-
"""热修探针：旧存档重复 NPC 去重 / 自然杂物清理 / 自定义物品保留 / 唐晨精确点击。"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:260]) if detail else ""), flush=True)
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
boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid.*function|Exception", l)]
check("no_boot_errors", not boot_errs, boot_errs[:4])


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def get_score(who, obj):
    s = "\n".join(send(f"scoreboard players get {who} {obj}", 0.3))
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def count_entities(selector):
    send("scoreboard players set #p probe_obj 0", 0.12)
    send(f"execute as @e[{selector}] run scoreboard players add #p probe_obj 1", 0.3)
    return get_score("#p", "probe_obj")


def want_count(name, selector, expected, wait=0.8):
    time.sleep(wait)
    n = count_entities(selector)
    ok = (n >= 2) if expected is None else (n == expected)
    check(name, ok, f"got={n} expected={'>=2' if expected is None else expected}")


send("gamerule sendCommandFeedback true", 0.2)
send("gamerule doMobSpawning false", 0.2)
send("gamerule randomTickSpeed 0", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player mp1 spawn", 2.0)
send("gamemode creative mp1", 0.2)
send("tp mp1 300 120 300", 0.5)

# ---------- 1. NPC 去重（模拟旧版 world_npcs 重复召唤 + 区块重载） ----------
send("kill @e[tag=probe_plain_keep]", 0.2)
for q in [302,303,304,305,307,308]:
    send(f"execute in minecraft:overworld run kill @e[type=minecraft:item,x={q},y=120,z={q},distance=..1]", 0.15)
for i in range(5):
    send(f'execute in minecraft:overworld run summon minecraft:villager 310 120 310 {{NoGravity:1b,Tags:["dl_npc_probe_dup"]}}', 0.25)
want_count("npc_duplicate_collapsed_to_1", "tag=dl_npc_probe_dup", 1, 1.2)

send("execute in minecraft:overworld run summon minecraft:villager 400 120 400 {NoGravity:1b,Tags:[\"dl_npc_probe_far\"]}", 0.3)
want_count("npc_single_far_kept", "tag=dl_npc_probe_far", 1, 0.6)

# 无 NPC 标签的普通村民不应被去重
for i in range(2):
    send('execute in minecraft:overworld run summon minecraft:villager 306 120 306 {NoGravity:1b,Tags:["probe_plain_keep"]}', 0.25)
want_count("plain_villagers_untouched", "type=minecraft:villager,tag=probe_plain_keep", None, 0.6)

# ---------- 2. 自然杂物加载清理 / 自定义物品保留 ----------
send("execute in minecraft:overworld run summon minecraft:item 302 120 302 {NoGravity:1b,Item:{id:\"minecraft:oak_sapling\",Count:1b}}", 0.4)
want_count("oak_sapling_discarded", "type=minecraft:item,x=302,y=120,z=302,distance=..3", 0, 0.9)
send("execute in minecraft:overworld run summon minecraft:item 303 120 303 {NoGravity:1b,Item:{id:\"twigs:twig\",Count:1b}}", 0.4)
want_count("twig_discarded", "type=minecraft:item,x=303,y=120,z=303,distance=..3", 0, 0.9)
send("execute in minecraft:overworld run summon minecraft:item 304 120 304 {NoGravity:1b,Item:{id:\"minecraft:wheat_seeds\",Count:1b}}", 0.4)
want_count("wheat_seeds_discarded", "type=minecraft:item,x=304,y=120,z=304,distance=..3", 0, 0.9)

# 金魂币：自定义雪球（CustomModelData）必须保留
send("execute in minecraft:overworld run summon minecraft:item 305 120 305 {NoGravity:1b,Item:{id:\"minecraft:snowball\",Count:1b,tag:{CustomModelData:1001,display:{Name:'{\"text\":\"金魂币\"}'}}}}", 0.4)
want_count("custom_snowball_kept", "type=minecraft:item,x=305,y=120,z=305,distance=..1", 1, 0.9)
# 带自定义模型数据的树苗（特殊情况）保留
send("execute in minecraft:overworld run summon minecraft:item 307 120 307 {NoGravity:1b,Item:{id:\"minecraft:oak_sapling\",Count:1b,tag:{CustomModelData:1}}}", 0.4)
want_count("custom_sapling_kept", "type=minecraft:item,x=307,y=120,z=307,distance=..1", 1, 0.9)
# 玩家 Q 丢出/投掷器丢出的树苗带 Thrower，必须保留
send("execute in minecraft:overworld run summon minecraft:item 308 120 308 {NoGravity:1b,Thrower:[I;1,2,3,4],Item:{id:\"minecraft:oak_sapling\",Count:1b}}", 0.4)
want_count("thrown_sapling_kept", "type=minecraft:item,x=308,y=120,z=308,distance=..1", None, 0.9)

# ---------- 3. 唐晨精确点击函数 ----------
send("tp mp1 300 120 300", 0.3)
send("execute as mp1 at @s run function douluo:gameplay/interact/use_story_clicked", 0.3)
r = send("tag mp1 add dl_click_tang_chen", 0.2)
before = len(lines)
send("execute as mp1 at @s run function douluo:gameplay/interact/use_story_clicked", 0.6)
out = "\n".join(lines[before:])
check("use_story_clicked_runs_no_error", "Unknown" not in out and "Failed" not in out, out[:200])
send("tag mp1 add probe_check", 0.15)
send("scoreboard players set #p probe_obj 0", 0.12)
send("execute if entity @a[name=mp1,tag=probe_check] run scoreboard players set #p probe_obj 1", 0.25)
check("probe_check_alive", get_score("#p", "probe_obj") == 1)

# 通过 tag 临时赋给 mp1 后调用函数：函数应调用 talk_tang_chen 并由清理行移除临时标签
send("tag mp1 remove dl_click_tang_chen", 0.12)
send("tag mp1 add dl_click_tang_chen", 0.15)
before = len(lines)
send("execute as mp1 at @s run function douluo:gameplay/interact/use_story_clicked", 0.8)
send("scoreboard players set #p probe_obj 0", 0.12)
send("execute if entity @a[name=mp1,tag=dl_click_tang_chen] run scoreboard players set #p probe_obj 1", 0.25)
check("click_tag_removed_after_use", get_score("#p", "probe_obj") == 0)
tt = [l for l in lines[before:] if "唐晨" in l or "Tang" in l or "963" in l or "clickEvent" in l]
print("tang_chen_output_lines=", len(tt))

send("stop", 1.5)
try:
    p.wait(timeout=15)
except Exception:
    p.kill()

print("\n=== HOTFIX PROBE:", "ALL_PASS" if not failures else f"FAIL {failures}", "===")