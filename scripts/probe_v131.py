# -*- coding: utf-8 -*-
"""V1.3.1 专项验证：
1) 唐门维度重复 NPC 清理 + 新数据包不再在无玩家时每秒重复召唤；玩家靠近时 ensure 去重自愈
2) ensure_realm 已建好（#tm_built=1/#tm_ver=2）走快速路径，不误触发重建
3) 40 级魂宗飞行：离开 Boss 战场 / 唐门战斗 / 过期 dl_nofly 标签后立即恢复 allowFlying
注：TP 假人跨维度必须 `execute in <dim> as v131bot run tp @s ...`，否则 /tp 目标会留在原维度。
"""
import re
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = ROOT / "work_gameplay" / "probe_v131_out.txt"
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
time.sleep(2.5)


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def score(name, obj):
    out = send(f"scoreboard players get {name} {obj}", 0.28)
    for l in out:
        m = re.search(r"has\s+(-?\d+)|is\s+(-?\d+)", l)
        if m:
            return int(m.group(1) if m.group(1) is not None else m.group(2))
    return None


def count_sel(selector):
    send("scoreboard players set #probe_cnt dl_tmp 0", 0.18)
    send(f"execute in douluo:tangmen_realm positioned 0 -16 0 as @e[{selector},distance=..200] run scoreboard players add #probe_cnt dl_tmp 1", 0.35)
    return score("#probe_cnt", "dl_tmp")


def count_tag(tag, typ=None):
    sel = (f"type={typ}," if typ else "") + f"tag={tag}"
    return count_sel(sel)


def count_all_tangmen():
    return count_sel("type=!minecraft:player")


def data_get(entity, path):
    out = send(f"data get entity {entity} {path}", 0.28)
    return " ".join(out)


def mayfly():
    t = data_get("v131bot", "abilities")
    m = re.search(r"mayfly:\s*(\d)b", t)
    return int(m.group(1)) if m else None


def has_tag(tag):
    return tag in data_get("v131bot", "Tags")


def tp_dim(dim, x, y, z, yaw=0, pitch=0):
    send(f"execute in {dim} as v131bot run tp @s {x} {y} {z} {yaw} {pitch}", 0.55)


# ===== 初始化 bot =====
send("scoreboard objectives add dl_tick dummy", 0.25)
send("player v131bot spawn", 1.5)
time.sleep(1.0)
for sc, val in [("dl_awakened", 1), ("dl_power", 99), ("dl_rings", 9), ("dl_tm_fight", 0), ("dl_wuhun", 1)]:
    send(f"scoreboard players set v131bot {sc} {val}", 0.2)
send("gamemode survival v131bot", 0.25)
send("effect give v131bot minecraft:resistance 9999 4", 0.25)
send("tag v131bot remove dl_nofly", 0.2)
tp_dim("minecraft:overworld", -1800, 72, 540, 0, 0)
time.sleep(0.8)

# ===== 1) 唐门实体与卡顿修复 =====
send("execute in douluo:tangmen_realm run forceload query", 0.4)
print("tm scores:", score("#tm_build", "dl_tmp"), score("#tm_built", "dl_tm_built"), score("#tm_ver", "dl_tmp"), flush=True)
pre_keeper = count_tag("dl_story_tangmen_keeper", "minecraft:marker")
pre_dugu = count_tag("dl_story_dugu_garden", "minecraft:marker")
pre_decor = count_tag("dl_tm_decor")
pre_total = count_all_tangmen()
print("pre tangmen:", pre_keeper, pre_dugu, pre_decor, "total", pre_total, flush=True)
check("pre_keeper_unique", pre_keeper == 1, pre_keeper)
check("pre_dugu_unique", pre_dugu == 1, pre_dugu)
check("pre_decor_preserved", pre_decor == 12, pre_decor)

# 无玩家在唐门时观察 8 秒，实体总数不得增长
time.sleep(8.0)
pre_total2 = count_all_tangmen()
check("no_growth_without_player", pre_total is not None and pre_total2 == pre_total, (pre_total, pre_total2))

# 玩家进入唐门入口（真正跨维度 TP：as bot + @s）
tp_dim("douluo:tangmen_realm", 0.5, -16, 24.5, 180, 0)
time.sleep(7.0)
check("tm_built_no_rebuild", score("#tm_build", "dl_tmp") == 0, score("#tm_build", "dl_tmp"))
check("tm_ok", score("#tm_ok", "dl_tmp") == 1, score("#tm_ok", "dl_tmp"))
k1 = count_tag("dl_story_tangmen_keeper", "minecraft:marker")
g1 = count_tag("dl_story_dugu_garden", "minecraft:marker")
total1 = count_all_tangmen()
print("after enter tangmen:", k1, g1, "total", total1, flush=True)
check("enter_keeper_unique", k1 == 1, k1)
check("enter_dugu_unique", g1 == 1, g1)

# 在守碑人附近伪造一个重复实体，等待 5 秒兜底自愈应清理回 1
send('execute in douluo:tangmen_realm run summon minecraft:marker 0 -16 18 {Tags:["dl_story_tangmen_keeper","dl_v130"]}', 0.4)
dup_k = count_tag("dl_story_tangmen_keeper", "minecraft:marker")
check("injected_keeper_duplicate", dup_k == 2, dup_k)
time.sleep(6.5)
heal_k = count_tag("dl_story_tangmen_keeper", "minecraft:marker")
check("keeper_self_heal_dedupe", heal_k == 1, heal_k)

# 靠近独孤博药园，注入重复 marker，等待 5 秒兜底自愈
tp_dim("douluo:tangmen_realm", 67, -16, 52, -90, 0)
time.sleep(6.0)
send('execute in douluo:tangmen_realm run summon minecraft:marker 67 -16 56 {Tags:["dl_story_dugu_garden","dl_v130"]}', 0.4)
dup_g = count_tag("dl_story_dugu_garden", "minecraft:marker")
check("injected_dugu_duplicate", dup_g == 2, dup_g)
time.sleep(6.5)
heal_g = count_tag("dl_story_dugu_garden", "minecraft:marker")
check("dugu_self_heal_dedupe", heal_g == 1, heal_g)

# 连续观察 12 秒总实体不增长
total_a = count_all_tangmen()
time.sleep(12.0)
total_b = count_all_tangmen()
print("stability totals:", total_a, "->", total_b, flush=True)
check("tangmen_entities_stable", total_a is not None and total_b is not None and abs(total_b - total_a) <= 2,
      (total_a, total_b))
k_end = count_tag("dl_story_tangmen_keeper", "minecraft:marker")
g_end = count_tag("dl_story_dugu_garden", "minecraft:marker")
check("keeper_still_unique", k_end == 1, k_end)
check("dugu_still_unique", g_end == 1, g_end)

# ===== 2) 飞行修复 =====
# 2a. 唐门普通状态（非战斗）40 级可飞
send("scoreboard players set v131bot dl_tm_fight 0", 0.25)
send("scoreboard players set v131bot dl_power 99", 0.25)
send("scoreboard players set v131bot dl_awakened 1", 0.25)
tp_dim("douluo:tangmen_realm", 0.5, -16, 24.5, 180, 0)
time.sleep(0.7)
mf = mayfly()
check("tangmen_normal_can_fly", mf == 1, mf)

# 2b. 唐门战斗：dl_tm_fight=1 + dl_nofly 禁飞
send("scoreboard players set v131bot dl_tm_fight 1", 0.25)
send("tag v131bot add dl_nofly", 0.3)
time.sleep(0.6)
mf_fight = mayfly()
fight_left = score("v131bot", "dl_tm_fight")
check("in_tangmen_fight_score_kept", fight_left == 1, fight_left)
check("tangmen_fight_no_fly", mf_fight == 0, mf_fight)

# 2c. 战斗结束（dl_tm_fight=0）→ 立刻清理过期 tag 并恢复飞行
send("scoreboard players set v131bot dl_tm_fight 0", 0.25)
time.sleep(0.7)
mf_after = mayfly()
tag_after = has_tag("dl_nofly")
check("tangmen_fight_end_can_fly", mf_after == 1, mf_after)
check("stale_nofly_removed", not tag_after, data_get("v131bot", "Tags")[-150:])

# 2d. 主世界残留 dl_nofly 标签（模拟异常退出/旧版残留）→ 自动清理并恢复
tp_dim("minecraft:overworld", -1800, 72, 540, 0, 0)
send("tag v131bot add dl_nofly", 0.3)
time.sleep(0.7)
mf_main = mayfly()
tag_main = has_tag("dl_nofly")
check("overworld_stale_tag_cleared_can_fly", mf_main == 1 and not tag_main, (mf_main, tag_main))

# 2e. Boss 战场禁飞；离开后恢复
tp_dim("douluo:boss_arena", 0.5, 40, 0.5, 0, 0)
time.sleep(0.7)
mf_arena = mayfly()
check("boss_arena_no_fly", mf_arena == 0, mf_arena)
tp_dim("minecraft:overworld", -1800, 72, 540, 0, 0)
time.sleep(0.8)
mf_left = mayfly()
check("leave_boss_arena_fly_restored", mf_left == 1, mf_left)

# 2f. 未到 40 级不能飞；升回 40+ 恢复
send("scoreboard players set v131bot dl_power 30", 0.3)
time.sleep(0.7)
mf_low = mayfly()
check("below_40_no_fly", mf_low == 0, mf_low)
send("scoreboard players set v131bot dl_power 40", 0.3)
time.sleep(0.7)
mf_40 = mayfly()
check("lv40_can_fly", mf_40 == 1, mf_40)

# ===== 3) 运行时错误检查 =====
errs = [l for l in lines if ("Failed to execute function" in l or "Couldn't load" in l or "Error:" in l
                             or "MinecraftException" in l or "Unknown or incomplete command" in l
                             or "Failed to load function" in l or "Parsing error" in l)
        and "UnsatisfiedLinkError" not in l and "required native library" not in l]
check("no_datapack_runtime_errors", not errs, errs[:5])
check("no_cant_keep_up", not any("Can't keep up" in l for l in lines),
      [l for l in lines if "Can't keep up" in l][:2])

send("stop", 1.0)
try:
    p.wait(timeout=25)
except Exception:
    p.kill()
f.close()
print("\nRESULT:", "ALL PASS" if not failures else f"FAIL {failures}", flush=True)
raise SystemExit(0 if not failures else 1)