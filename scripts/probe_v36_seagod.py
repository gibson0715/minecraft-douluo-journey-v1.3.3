# -*- coding: utf-8 -*-
"""V1.2.7 / v36 服务端探针：海神九考全流程 + 杀神领域 + 海神神位奖励 + 魂兽生态分区命令。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v36_seagod.log"
lines = []
seq = [0]


def main():
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", bufsize=1)
    f = open(LOG, "w", encoding="utf-8")

    def reader():
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()
    threading.Thread(target=reader, daemon=True).start()

    start = time.time()
    while time.time() - start < 150 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")
    if not any("Done (" in l for l in lines):
        print("\n".join(lines[-40:]))
        p.kill()
        return 2
    time.sleep(3.0)

    failures = []

    def send(cmd, wait=0.35, quiet=True, show=False):
        idx = len(lines)
        if not quiet or show:
            print(">>>", cmd)
        try:
            p.stdin.write(cmd + "\n")
            p.stdin.flush()
        except Exception as e:
            failures.append(f"send fail {cmd}: {e}")
            return []
        time.sleep(wait)
        out = lines[idx:]
        if show:
            for l in out:
                print("   |", l)
        return out

    def cond_ok(cond, dim=None, wait=0.42):
        seq[0] += 1
        tag = "Q%d" % seq[0]
        pre = "execute in %s " % dim if dim else "execute "
        cmd = pre + ("unless " if cond.startswith("unless ") else "if ") + cond.replace("unless ", "", 1) + " run say CHK_" + tag
        send(cmd, wait)
        return any(("CHK_" + tag) in l for l in lines)

    def check(tag, cond, dim=None):
        ok = cond_ok(cond, dim)
        if ok:
            print("OK  ", tag)
        else:
            print("FAIL", tag, "|", cond)
            failures.append(tag + " | " + cond)
        return ok

    def score(obj):
        out = send("scoreboard players get v36bot %s" % obj, 0.25)
        m = re.search(r"has (-?\d+)", "\n".join(out))
        if not m:
            # scoreboard get 有时在下一行才回显
            out = send("scoreboard players get v36bot %s" % obj, 0.35)
            m = re.search(r"has (-?\d+)", "\n".join(out))
        return int(m.group(1)) if m else None

    def wait_score(obj, want, timeout=8.0):
        t0 = time.time()
        vals = []
        while time.time() - t0 < timeout:
            v = score(obj)
            vals.append(v)
            if v == want:
                return True, v
            time.sleep(0.35)
        return False, vals[-1] if vals else None

    def wait_cond(cond, timeout=8.0, dim=None):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if cond_ok(cond, dim=dim, wait=0.35):
                return True
            time.sleep(0.35)
        return False

    def clear_count(item_pred, wait=0.3):
        out = send("clear v36bot %s 0" % item_pred, wait)
        txt = "\n".join(out)
        m = re.search(r"Found (\d+) matching", txt)
        if not m:
            m = re.search(r"Removed (\d+)", txt)
        return int(m.group(1)) if m else 0

    def data_get(sel, path, wait=0.35):
        out = send("data get entity %s %s" % (sel, path), wait)
        return "\n".join(out)

    def has_effect(txt, eid, amp=None):
        for m in re.finditer(r"\{([^{}]*)\}", txt):
            seg = m.group(1)
            mi = re.search(r"Id:\s*(\d+)", seg)
            ma = re.search(r"Amplifier:\s*(\d+)", seg)
            if mi and int(mi.group(1)) == eid:
                if amp is None or (ma and int(ma.group(1)) == amp):
                    return True
        return False

    def check_player_dim(tag, name="v36bot", dim="douluo:seagod_realm"):
        seq[0] += 1
        q = "Q%d" % seq[0]
        send("execute as %s at @s if dimension %s run say CHK_%s" % (name, dim, q), 0.45)
        ok = any(("CHK_" + q) in l for l in lines)
        if ok:
            print("OK  ", tag)
        else:
            print("FAIL", tag, "| player not in", dim)
            failures.append(tag + " | player not in " + dim)
        return ok

    # 等待服务器主线程完全空闲（首次加载新维度/生成区块可能卡顿数十秒）
    for _ in range(90):
        send("say PING_START", 0.25)
        if any("PING_START" in l for l in lines):
            break
        time.sleep(0.8)
    print("main thread responsive:", any("PING_START" in l for l in lines))
    time.sleep(0.5)

    # ---- 1) 启动检查：函数解析错误扫描 ----
    bad = [l for l in lines if any(k in l for k in ("Couldn't load", "Failed to load function", "Unknown function",
                                                      "Parsing error", "Could not parse", "Invalid argument"))]
    bad_seagod = [l for l in lines if "seagod" in l.lower() and ("error" in l.lower() or "unknown" in l.lower() or "failed" in l.lower())]
    if bad or bad_seagod:
        failures.append("load/parse errors")
        print("LOAD ERRORS:")
        for l in (bad + bad_seagod)[:30]:
            print("  ", l)
    else:
        print("OK   no datapack function parse errors")

    # ---- 2) 维度与场景 ----
    send("forceload add -80 -80 80 80", 0.4)
    send("forceload add -16 -16 16 16", 0.4)
    send("fill -16 100 -16 16 100 16 minecraft:stone", 0.4)
    send("setworldspawn 0 101 0", 0.2)
    check("DIM_LOADED", "entity @e[type=minecraft:marker,tag=dl_sg_realm_built_v36]", dim="douluo:seagod_realm")
    check("MARKER_T1_TOP", "entity @e[type=minecraft:marker,tag=dl_sg_t1_top]", dim="douluo:seagod_realm")
    check("MARKER_T2_END", "entity @e[type=minecraft:marker,tag=dl_sg_t2_end]", dim="douluo:seagod_realm")
    check("MARKER_T3_PILLAR", "entity @e[type=minecraft:marker,tag=dl_sg_t3_pillar]", dim="douluo:seagod_realm")
    check("MARKER_ALTAR", "entity @e[type=minecraft:marker,tag=dl_sg_altar_marker]", dim="douluo:seagod_realm")
    check("TRIDENT_DISPLAY_BUILT", "entity @e[type=minecraft:item_display,tag=dl_sg_trident_display]", dim="douluo:seagod_realm")

    # ---- 3) 假玩家与开局 ----
    out = send("player v36bot spawn", 1.2, show=True)
    t0 = time.time()
    while time.time() - t0 < 15 and not any("v36bot joined the game" in l for l in lines):
        time.sleep(0.3)
    time.sleep(1.2)
    send("gamemode creative v36bot", 0.3)
    send("tp v36bot 0 101 0", 0.3)
    send("kill @e[type=minecraft:item]", 0.2)
    send("clear v36bot", 0.3)
    send("effect clear v36bot", 0.2)
    send("time set midnight", 0.2)
    send("weather clear", 0.2)
    check("GLOBAL_TICK_RUNNING", "score #tick dl_tick matches 1..")
    for ln in ("dl_awakened", "dl_power", "dl_rings", "dl_bone", "dl_ringyr1", "dl_ringyr2", "dl_ringyr3",
               "dl_ringyr4", "dl_ringyr5", "dl_ringyr6", "dl_ringyr7", "dl_ringyr8", "dl_ringyr9"):
        send("scoreboard players add v36bot %s 0" % ln, 0.1)
    send("scoreboard players set v36bot dl_awakened 1", 0.12)
    send("scoreboard players set v36bot dl_power 90", 0.12)
    send("scoreboard players set v36bot dl_rings 9", 0.12)
    send("scoreboard players set v36bot dl_bone 1", 0.12)
    for i in range(1, 10):
        send("scoreboard players set v36bot dl_ringyr%d 1000" % i, 0.08)
    send("execute as v36bot run function douluo:gameplay/seagod/cheat_reset", 0.6)
    check("BOT_ALIVE", "entity @a[name=v36bot]")
    check("CHEAT_RESET_ZERO", "score v36bot dl_seagod matches 0")
    # 波塞西对话在 0 阶段可调用不报错
    send("execute as v36bot run function douluo:gameplay/story/talk_bo_sai_xi", 0.5)
    # 正式开启
    send("execute as v36bot at v36bot run function douluo:gameplay/seagod/start", 0.7)
    check("START_SCORE1", "score v36bot dl_seagod matches 1")
    check_player_dim("START_IN_REALM")
    if not wait_cond("entity @a[name=v36bot,tag=dl_sg_t1]", 6.0, dim="douluo:seagod_realm"):
        failures.append("stage1 tag not set")
        print("FAIL stage1 tag")
    else:
        print("OK   stage1 tag")
    eff = data_get("v36bot", "ActiveEffects")
    if has_effect(eff, 2, 1):
        print("OK   stage1 slowness II")
    else:
        failures.append("stage1 slowness II missing: " + eff[-240:])
        print("FAIL stage1 slowness effect", eff[-260:])

    # ---- 4) 第一考：到顶台 ----
    send("execute in douluo:seagod_realm run tp v36bot 5 13 18", 0.3)
    ok, v = wait_score("dl_seagod", 2, 6.0)
    check("T1_PASS_SCORE2", "score v36bot dl_seagod matches 2")
    check("T1_AFF5", "score v36bot dl_seagod_affinity matches 5")

    # ---- 5) 第二考：到终点 + 魔魂大白鲨存在 ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t2]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage2 tag")
    else:
        failures.append("stage2 tag not set")
        print("FAIL stage2 tag")
    check("T2_SEA_BEAST_DOLPHIN", "entity @e[type=minecraft:dolphin,tag=dl_sg_sea_beast]", dim="douluo:seagod_realm")
    send("execute in douluo:seagod_realm run tp v36bot -30 -19 3", 0.3)
    ok, v = wait_score("dl_seagod", 3, 6.0)
    check("T2_PASS_SCORE3", "score v36bot dl_seagod matches 3")
    check("T2_AFF10", "score v36bot dl_seagod_affinity matches 10")

    # ---- 6) 第三考：沉银柱坚持（设 p=59 加速验证 60 秒通过分支） ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t3]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage3 tag")
    else:
        failures.append("stage3 tag not set")
        print("FAIL stage3 tag")
    send("scoreboard players set v36bot dl_seagod_p 59", 0.25)
    ok, v = wait_score("dl_seagod", 4, 6.0)
    check("T3_PASS_SCORE4", "score v36bot dl_seagod matches 4")
    check("T3_AFF25", "score v36bot dl_seagod_affinity matches 25")

    # ---- 7) 第四考：邪魔虎鲸王（6000 血 Ravager） ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t4]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage4 tag")
    else:
        failures.append("stage4 tag not set")
        print("FAIL stage4 tag")
    if wait_cond("entity @e[type=minecraft:ravager,tag=dl_sg_t4_boss]", 6.0, dim="douluo:seagod_realm"):
        print("OK   t4 boss spawned")
    else:
        failures.append("t4 boss not spawned")
        print("FAIL t4 boss not spawned")
    hp4 = data_get("@e[type=minecraft:ravager,tag=dl_sg_t4_boss,limit=1]", "Health")
    if "6000" in hp4:
        print("OK   t4 boss hp 6000")
    else:
        print("WARN t4 hp parse:", hp4[-200:])
    send("execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]", 0.35)
    ok, v = wait_score("dl_seagod", 5, 6.0)
    check("T4_PASS_SCORE5", "score v36bot dl_seagod matches 5")
    check("T4_AFF35", "score v36bot dl_seagod_affinity matches 35")

    # ---- 8) 第五考：七圣柱守护者连战 ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t5]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage5 tag")
    else:
        failures.append("stage5 tag not set")
        print("FAIL stage5 tag")
    if wait_cond("entity @e[type=!minecraft:player,tag=dl_sg_guardian]", 6.0, dim="douluo:seagod_realm"):
        print("OK   guardian 1 spawned")
    else:
        failures.append("guardian 1 not spawned")
        print("FAIL guardian 1 not spawned")
    for i in range(1, 8):
        send("execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_guardian]", 0.25)
        t0 = time.time()
        while time.time() - t0 < 4.5:
            if score("dl_seagod") == 6:
                break
            if cond_ok("entity @e[type=!minecraft:player,tag=dl_sg_guardian]", dim="douluo:seagod_realm", wait=0.3):
                break
            time.sleep(0.25)
        if score("dl_seagod") == 6:
            break
    ok, v = wait_score("dl_seagod", 6, 5.0)
    check("T5_PASS_SCORE6", "score v36bot dl_seagod matches 6")
    check("T5_AFF50", "score v36bot dl_seagod_affinity matches 50")
    check("T5_NO_EXTRA_GUARDIAN", "unless entity @e[type=!minecraft:player,tag=dl_sg_guardian]", dim="douluo:seagod_realm")

    # ---- 9) 第六考：波塞西投影（100000 血）坚持一炷香 ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t6]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage6 tag")
    else:
        failures.append("stage6 tag not set")
        print("FAIL stage6 tag")
    if wait_cond("entity @e[type=!minecraft:player,tag=dl_sg_bosai]", 6.0, dim="douluo:seagod_realm"):
        print("OK   bosai projection spawned")
    else:
        failures.append("bosai projection not spawned")
        print("FAIL bosai projection not spawned")
    hp6 = data_get("@e[type=!minecraft:player,tag=dl_sg_bosai,limit=1]", "Health")
    if "100000" in hp6:
        print("OK   bosai hp 100000")
    else:
        print("WARN bosai hp parse:", hp6[-200:])
    send("scoreboard players set v36bot dl_seagod_t 59", 0.25)
    ok, v = wait_score("dl_seagod", 7, 6.0)
    check("T6_PASS_SCORE7", "score v36bot dl_seagod matches 7")
    check("T6_AFF70", "score v36bot dl_seagod_affinity matches 70")
    check("T6_BOSAI_CLEANED", "unless entity @e[type=!minecraft:player,tag=dl_sg_bosai]", dim="douluo:seagod_realm")

    # ---- 10) 第七考：拔出海神三叉戟 ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t7]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage7 tag")
    else:
        failures.append("stage7 tag not set")
        print("FAIL stage7 tag")
    check("T7_TRIDENT_DISPLAY", "entity @e[type=minecraft:item_display,tag=dl_sg_trident_display]", dim="douluo:seagod_realm")
    send("execute in douluo:seagod_realm run tp v36bot 0.5 -20 5.5", 0.3)
    send("execute as v36bot at v36bot run function douluo:gameplay/seagod/trial7_pull", 0.8)
    check("T7_PASS_SCORE8", "score v36bot dl_seagod matches 8")
    check("T7_AFF85", "score v36bot dl_seagod_affinity matches 85")
    tr = clear_count("minecraft:trident")
    if tr == 1:
        print("OK   T7_TRIDENT_ITEM")
    else:
        failures.append("trident item count=%s" % tr)
        print("FAIL T7_TRIDENT_ITEM count=", tr)
    check("T7_DISPLAY_REMOVED", "unless entity @e[type=minecraft:item_display,tag=dl_sg_trident_display]", dim="douluo:seagod_realm")

    # ---- 11) 第八考：九环+魂骨，击败深海魔鲸王幻影（8000 血） ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t8]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage8 tag")
    else:
        failures.append("stage8 tag not set")
        print("FAIL stage8 tag")
    print("DBG stage8 rings=%s bone=%s" % (score("dl_rings"), score("dl_bone")))
    print("DBG stage8 tags wait/ready:", cond_ok("entity @a[name=v36bot,tag=dl_sg_t8_wait]", dim="douluo:seagod_realm"), cond_ok("entity @a[name=v36bot,tag=dl_sg_t8_ready]", dim="douluo:seagod_realm"))
    if wait_cond("entity @e[type=!minecraft:player,tag=dl_sg_t8_boss]", 6.0, dim="douluo:seagod_realm"):
        print("OK   t8 boss spawned")
    else:
        failures.append("t8 boss not spawned")
        print("FAIL t8 boss not spawned")
        print("DBG stage8 post tags wait/ready:", cond_ok("entity @a[name=v36bot,tag=dl_sg_t8_wait]", dim="douluo:seagod_realm"), cond_ok("entity @a[name=v36bot,tag=dl_sg_t8_ready]", dim="douluo:seagod_realm"))
    hp8 = data_get("@e[type=!minecraft:player,tag=dl_sg_t8_boss,limit=1]", "Health")
    if "8000" in hp8:
        print("OK   t8 boss hp 8000")
    else:
        print("WARN t8 hp parse:", hp8[-200:])
    send("execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]", 0.35)
    ok, v = wait_score("dl_seagod", 9, 6.0)
    check("T8_PASS_SCORE9", "score v36bot dl_seagod matches 9")
    check("T8_AFF115", "score v36bot dl_seagod_affinity matches 115")

    # ---- 12) 第九考：七情按钮七次 + 神位传承奖励 ----
    if wait_cond("entity @a[name=v36bot,tag=dl_sg_t9]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage9 tag")
    else:
        failures.append("stage9 tag not set")
        print("FAIL stage9 tag")
    send("clear v36bot", 0.3)
    for i in range(7):
        send("execute as v36bot at v36bot run function douluo:gameplay/seagod/trial9_next", 0.35)
    ok, v = wait_score("dl_seagod", 10, 4.0)
    check("T9_GOD_SCORE10", "score v36bot dl_seagod matches 10")
    check("T9_AFF115", "score v36bot dl_seagod_affinity matches 115")
    check("T9_GOD_SCORE1", "score v36bot dl_god matches 1")
    check("T9_TAGS", "entity @a[name=v36bot,tag=dl_god,tag=dl_god_seagod,tag=dl_sg_complete]")
    check("T9_RINGYR1_51000", "score v36bot dl_ringyr1 matches 51000")
    check("T9_BLESSING_EFFECTS_1", "entity @a[name=v36bot,tag=dl_god]")
    time.sleep(1.2)
    eff2 = data_get("v36bot", "ActiveEffects")
    if all(has_effect(eff2, eid) for eid in (13, 16, 5, 11)):
        print("OK   T9_BLESSING_EFFECTS (water_breathing/night_vision/strength/resistance)")
    else:
        fail_txt = "blessing effects missing: " + eff2[-320:]
        failures.append(fail_txt)
        print("FAIL", fail_txt)
    # 给物品检查
    heart = clear_count("minecraft:heart_of_the_sea")
    helm = clear_count("minecraft:netherite_helmet")
    chest = clear_count("minecraft:netherite_chestplate")
    legs = clear_count("minecraft:netherite_leggings")
    boots = clear_count("minecraft:netherite_boots")
    gold = clear_count("minecraft:snowball{CustomModelData:2201}")
    cryst = clear_count("minecraft:snowball{CustomModelData:2217}")
    bone = clear_count("minecraft:snowball{CustomModelData:2218}")
    if heart == 1 and helm == 1 and chest == 1 and legs == 1 and boots == 1 and gold == 300 and cryst == 20 and bone == 4:
        print("OK   T9_REWARDS (heart 1, 4 armor, 300 gold, 20 crystal, 4 bone)")
    else:
        failures.append("T9 rewards mismatch heart=%s armor=%s/%s/%s/%s gold=%s cryst=%s bone=%s" % (
            heart, helm, chest, legs, boots, gold, cryst, bone))
        print("FAIL T9_REWARDS", heart, helm, chest, legs, boots, gold, cryst, bone)
    # 完成后波塞西对话不报错
    send("tp v36bot 0 101 0", 0.3)
    send("execute as v36bot run function douluo:gameplay/story/talk_bo_sai_xi", 0.5)
    # 完成后直接点旧七情按钮不应再触发剧情（trial9_show 有 return 0 守卫）
    out_show = send("execute as v36bot run function douluo:gameplay/seagod/trial9_show", 0.4)
    if any("七情考验" in l for l in out_show):
        failures.append("trial9_show still outputs after god")
        print("FAIL trial9_show after god")
    else:
        print("OK   trial9_show guarded after god")

    # ---- 13) 杀神领域：百胜奖励 + 光环效果 + 唐晨觉醒 ----
    # 在 seagod_realm 测试：主世界每 40t 会清剿原版生物（SoulBeastManager.purgeVanillaMobs），僵尸会被秒清
    send("execute in douluo:seagod_realm run tp v36bot 0.5 -20 8.5 180 0", 0.4)
    send("execute in douluo:seagod_realm run kill @e[type=minecraft:zombie,tag=probe_z]", 0.3)
    send("execute in douluo:seagod_realm run summon minecraft:zombie 5.5 -20 8.5 {Tags:[\"probe_z\"],NoAI:1b,PersistenceRequired:1b}", 0.3)
    send("execute as v36bot at v36bot run function douluo:gameplay/shalu/hundred", 0.6)
    check("SHALU_HUNDRED_TAG", "entity @a[name=v36bot,tag=dl_hundred,tag=dl_killing_domain]")
    send("execute as v36bot at v36bot run function douluo:gameplay/shalu/killing_domain_aura", 0.5)
    z_eff = "\n".join(send("execute in douluo:seagod_realm run data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] ActiveEffects", 0.5))
    if has_effect(z_eff, 18) and has_effect(z_eff, 2):
        print("OK   KILLING_DOMAIN zombie weakness+slowness (base)")
    else:
        failures.append("zombie effects base missing: " + z_eff[-240:])
        print("FAIL KILLING_DOMAIN zombie base", z_eff[-240:])
    bot_eff = data_get("v36bot", "ActiveEffects")
    if has_effect(bot_eff, 1):
        print("OK   KILLING_DOMAIN self speed")
    else:
        failures.append("self speed missing: " + bot_eff[-240:])
        print("FAIL KILLING_DOMAIN self speed", bot_eff[-240:])
    # 觉醒：击杀唐晨奖励函数 -> awakened 标签 + 范围 16 + 虚弱 II
    send("execute as v36bot at v36bot run function douluo:gameplay/boss/reward_tang_chen", 0.6)
    check("SHALU_AWAKENED_TAG", "entity @a[name=v36bot,tag=dl_killing_domain_awakened]")
    send("execute in douluo:seagod_realm run kill @e[type=minecraft:zombie,tag=probe_z]", 0.3)
    send("execute in douluo:seagod_realm run summon minecraft:zombie 14.5 -20 8.5 {Tags:[\"probe_z\"],NoAI:1b,PersistenceRequired:1b}", 0.3)
    send("execute as v36bot at v36bot run function douluo:gameplay/shalu/killing_domain_aura", 0.5)
    z_eff2 = "\n".join(send("execute in douluo:seagod_realm run data get entity @e[type=minecraft:zombie,tag=probe_z,limit=1] ActiveEffects", 0.5))
    if has_effect(z_eff2, 18, 1):
        print("OK   KILLING_DOMAIN awakened range16 weakness II")
    else:
        failures.append("zombie effects awakened missing: " + z_eff2[-260:])
        print("FAIL KILLING_DOMAIN awakened", z_eff2[-260:])
    send("execute in douluo:seagod_realm run kill @e[type=minecraft:zombie,tag=probe_z]", 0.2)

    # ---- 14) 帮助/作弊页 & 魂兽分区命令 ----
    send("execute as v36bot run function douluo:gameplay/help", 0.5)
    send("execute as v36bot run function douluo:gameplay/help_cheats", 0.4)
    send("execute as v36bot run function douluo:gameplay/help_cheats/seagod", 0.5)
    send("execute as v36bot run function douluo:gameplay/help_cheats/shalu", 0.4)
    send("execute as v36bot run function douluo:gameplay/seagod/cheat_jump_3", 0.6)
    check("CHEAT_JUMP3", "score v36bot dl_seagod matches 3")
    check("CHEAT_JUMP3_AFF10", "score v36bot dl_seagod_affinity matches 10")
    send("execute as v36bot run function douluo:gameplay/seagod/cheat_clear_domain", 0.4)
    check("CHEAT_CLEAR_DOMAIN", "unless entity @a[name=v36bot,tag=dl_killing_domain]")

    # 核心区半径规则核验（server_test 测试世界为平原群系，无法直接测自定义群系；用 core 子命令核验纯半径逻辑）
    for label, (cx, cz), want in [("XD_CENTER", (1984, 422), "CORE"), ("XD_INSIDE", (1984, 600), "CORE"),
                                   ("XD_OUTSIDE", (1984, 640), "OUTER"), ("HUNT_SOUL", (-1252, -232), "CORE"),
                                   ("LUORI", (-520, -1686), "CORE"), ("ROYAL", (1120, -1130), "CORE")]:
        o = send("douluo_beast core %d %d" % (cx, cz), 0.45)
        txt = "\n".join(o)
        got = "CORE" if "CORE" in txt else ("OUTER" if "OUTER" in txt else "?")
        if got == want:
            print("OK  ", label)
        else:
            failures.append("core check %s got %s want %s" % (label, got, want))
            print("FAIL", label, got, want)
    o_none = send("execute in douluo:seagod_realm run douluo_beast zone", 0.5)
    if any("NONE" in l for l in o_none):
        print("OK   BEAST_ZONE_NON_OVERWORLD")
    else:
        failures.append("beast zone in seagod_realm not NONE")
        print("FAIL BEAST_ZONE_NON_OVERWORLD")
    for coord in [(1984, 90, 422), (0, 100, 0)]:
        send("execute positioned %d %d %d run douluo_beast zone" % coord, 0.45, show=True)

    # ---- 15) 再次扫描执行错误 ----
    err_pat = re.compile(r"(Unknown command|Incorrect argument|Expected .* but|Failed to execute|No such entity|"
                         r"Invalid UUID|Could not execute|Unknown function|Parsing error|Failed to load function)")
    err_lines = [l for l in lines if err_pat.search(l)]
    # 忽略探针里故意对不存在实体做 data get 的 “No entity was found”
    err_lines = [l for l in err_lines if "No entity was found" not in l]
    if err_lines:
        print("COMMAND ERRORS DETECTED:", len(err_lines))
        for l in err_lines[:50]:
            print("  ", l)
        failures.append("command errors: %d" % len(err_lines))
    else:
        print("OK   no command execution errors in log")

    print("FAILURES:", len(failures))
    for x in failures:
        print(" -", x)

    send("player v36bot kill", 0.3)
    send("stop", 1.0)
    try:
        p.wait(timeout=25)
    except Exception:
        p.kill()
    f.close()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())