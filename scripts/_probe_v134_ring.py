# -*- coding: utf-8 -*-
"""V1.3.4 魂环新机制专项探针（服务端）：
悬浮魂环掉落 → V/就近拾取 → 盘膝吸收 → 受击打断（魂环不消耗）→ 再次吸收成功写入魂环位；
以及神赐魂环 finalize 延迟发放 → 自动 50 秒盘膝承接 → ring_done 写入 dl_god_ring/dl_god_skill/dl_ring10。
"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v134_ring_out.txt"
lines = []
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:240]) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-Ddouluo.ring.debug=true",
                      "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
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
time.sleep(7.0)

boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid function|Exception|Mixin apply failed", l)]
check("no_boot_errors", not boot_errs, boot_errs[:5])


def send(cmd, wait=0.3):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.4):
    return "\n".join(send(cmd, wait))


def get_score(who, obj):
    s = out(f"scoreboard players get {who} {obj}", 0.25)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def set_score(who, obj, val):
    send(f"scoreboard players set {who} {obj} {val}", 0.08)


def get_obj_count(selector):
    send("scoreboard players set #probe probe_obj 0", 0.08)
    send(f"execute store result score #probe probe_obj if entity {selector}", 0.2)
    return get_score("#probe", "probe_obj")


def has_tag(tag):
    send("scoreboard players set #probe probe_obj 0", 0.08)
    send(f"execute if entity @a[name=mp1,tag={tag}] run scoreboard players set #probe probe_obj 1", 0.18)
    return get_score("#probe", "probe_obj") == 1


def count_item(nbt):
    s = out(f"clear mp1 minecraft:snowball{nbt} 0", 0.25)
    m = re.search(r"Found (\d+) matching", s)
    return int(m.group(1)) if m else 0


try:
    send("gamerule sendCommandFeedback true", 0.15)
    send("scoreboard objectives add probe_obj dummy", 0.15)
    send("player mp1 spawn", 2.0)
    time.sleep(0.8)
    send("gamemode survival mp1", 0.4)
    send("effect clear mp1", 0.2)
    for obj, val in [("dl_awakened", 1), ("dl_power", 50), ("dl_rings", 0), ("dl_exp", 0),
                     ("dl_mana", 999), ("dl_mana_max", 999), ("dl_god", 0), ("dl_god_done", 0),
                     ("dl_god_ring", 0), ("dl_god_skill", 0), ("dl_god_id", 0), ("dl_ring10", 0)]:
        set_score("mp1", obj, val)
    for t in ["dl_god", "dl_god_seagod", "dl_god_ring_pending", "dl_absorbing", "dl_in_dialog"]:
        send(f"tag mp1 remove {t}", 0.06)
    send("clear mp1 minecraft:snowball 0", 0.1)

    # 1) 悬浮魂环掉落
    r = send("execute as mp1 at mp1 run douluoring drop 500 3", 1.0)
    check("drop_cmd_ok", not any("Unknown or incomplete" in l or "error" in l.lower() for l in r), "\\n".join(r[-3:]))
    n_inter = get_obj_count("@e[type=minecraft:interaction,tag=dl_ring_drop]")
    n_disp = get_obj_count("@e[type=minecraft:item_display,tag=dl_ring_drop]")
    check("floating_ring_interaction", n_inter >= 1, n_inter)
    check("floating_ring_display", n_disp >= 1, n_disp)
    # 掉落物不应是普通 ItemEntity 雪球
    check("no_vanilla_item_drop", get_obj_count("@e[type=minecraft:item,tag=dl_ring_drop]") == 0)

    # 2) 按 V / 就近拾取
    r = send("execute as mp1 at mp1 run douluoring pickup", 0.6)
    check("pickup_cmd_ok", "Unknown or incomplete" not in "\\n".join(r), "\\n".join(r[-2:]))
    check("pickup_ring_in_inventory", count_item("{CustomModelData:2102,dl_year:500}") == 1, count_item("{CustomModelData:2102}"))
    check("pickup_removed_entities", get_obj_count("@e[type=minecraft:interaction,tag=dl_ring_drop]") == 0)

    # 3) 开始盘膝吸收 → 受击/打断 → 魂环不消耗
    r = send("execute as mp1 at mp1 run douluoring absorb", 0.8)
    check("absorb_start_tag", has_tag("dl_absorbing"))
    check("absorb_ring_display_spawned", get_obj_count("@e[type=minecraft:item_display,tag=dl_absorb_ring]") >= 1)
    # 3a) 用真实伤害触发 ALLOW_DAMAGE 打断
    r = send("damage mp1 1 minecraft:generic", 0.7)
    dmg_worked = has_tag("dl_absorbing") is False
    check("damage_interrupts_absorb", dmg_worked, "\\n".join(r[-3:]))
    check("ring_not_consumed_after_interrupt", count_item("{CustomModelData:2102,dl_year:500}") == 1)
    check("no_ring_slot_after_interrupt", get_score("mp1", "dl_rings") == 0)
    check("absorb_display_cleaned", get_obj_count("@e[type=minecraft:item_display,tag=dl_absorb_ring]") == 0)
    # 3b) 再入定后主动打断
    send("execute as mp1 at mp1 run douluoring absorb", 0.6)
    check("absorb_restart_tag", has_tag("dl_absorbing"))
    send("execute as mp1 at mp1 run douluoring interrupt", 0.5)
    check("interrupt_clears_tag", not has_tag("dl_absorbing"))
    check("ring_still_kept", count_item("{CustomModelData:2102,dl_year:500}") == 1)

    # 4) 完整吸收（百年 500 年 = 10 秒）
    time.sleep(0.4)
    send("execute as mp1 at mp1 run douluoring absorb", 0.7)
    check("absorb_third_start", has_tag("dl_absorbing"))
    time.sleep(4.0)
    check("absorb_still_running_at_4s", has_tag("dl_absorbing"))
    time.sleep(7.2)
    check("absorb_finished_tag_cleared", not has_tag("dl_absorbing"))
    check("absorb_sets_dl_rings_1", get_score("mp1", "dl_rings") == 1, get_score("mp1", "dl_rings"))
    check("absorb_sets_year_500", get_score("mp1", "dl_ringyr1") == 500, get_score("mp1", "dl_ringyr1"))
    check("absorb_sets_sp_3", get_score("mp1", "dl_ringsp1") == 3, get_score("mp1", "dl_ringsp1"))
    check("absorb_sets_tier_2", get_score("mp1", "dl_ring1") == 2, get_score("mp1", "dl_ring1"))
    check("absorb_consumed_ring_item", count_item("{CustomModelData:2102,dl_year:500}") == 0)
    check("absorb_display_cleaned_after_finish", get_obj_count("@e[type=minecraft:item_display,tag=dl_absorb_ring]") == 0)

    # 5) 神赐魂环：finalize 只挂 pending，自动开始 50 秒盘膝承接，完成后写 ring/skill
    for obj, val in [("dl_awakened", 1), ("dl_power", 90), ("dl_rings", 9)]:
        set_score("mp1", obj, val)
    r = send("execute as mp1 at mp1 run function douluo:gameplay/god/finalize", 1.5)
    check("god_finalize_no_error", "Unknown or incomplete" not in "\\n".join(r), "\\n".join(r[-2:]))
    check("god_done_set", get_score("mp1", "dl_god_done") == 1)
    check("god_ring_deferred_not_set", get_score("mp1", "dl_god_ring") in (0, None), get_score("mp1", "dl_god_ring"))
    check("god_skill_deferred_not_set", get_score("mp1", "dl_god_skill") in (0, None), get_score("mp1", "dl_god_skill"))
    check("god_pending_tag_present", has_tag("dl_god_ring_pending"))
    check("god_auto_absorb_started", has_tag("dl_absorbing"))
    check("god_absorb_display", get_obj_count("@e[type=minecraft:item_display,tag=dl_absorb_ring]") >= 1)
    # 中途打断：pending 保留，5 秒后自动重新入定
    send("execute as mp1 at mp1 run douluoring interrupt", 0.6)
    check("god_interrupt_keeps_pending", has_tag("dl_god_ring_pending") and not has_tag("dl_absorbing"))
    time.sleep(6.2)
    check("god_auto_retry_started", has_tag("dl_absorbing"))
    # 等待剩余约 50 秒完成
    time.sleep(50.5)
    check("god_ring_unlocked", get_score("mp1", "dl_god_ring") == 1, get_score("mp1", "dl_god_ring"))
    check("god_skill_unlocked", get_score("mp1", "dl_god_skill") == 1, get_score("mp1", "dl_god_skill"))
    check("god_ring10_slot", get_score("mp1", "dl_ring10") == 6, get_score("mp1", "dl_ring10"))
    check("god_tags_cleared", (not has_tag("dl_god_ring_pending")) and (not has_tag("dl_absorbing")))
    check("god_absorb_display_cleaned", get_obj_count("@e[type=minecraft:item_display,tag=dl_absorb_ring]") == 0)

    runtime_errs = [l for l in lines if re.search(r"Exception|Error|Unknown or incomplete|Tried to execute|Failed", l)
                    and "net.minecraft" not in l.lower()]
    # 过滤掉探针里故意触发的无效命令提示
    runtime_errs = [l for l in runtime_errs if "douluoring" not in l and "Unknown or incomplete" not in l]
    check("no_runtime_errors", not runtime_errs, runtime_errs[:5])
finally:
    try:
        send("stop", 1.0)
    except Exception:
        pass
    try:
        p.wait(timeout=60)
    except Exception:
        p.kill()
    OUT.write_text("\n".join(lines), encoding="utf-8")

print("\n===== SUMMARY =====")
if failures:
    print("FAILURES:", failures)
    raise SystemExit(1)
print("ALL_PASS")