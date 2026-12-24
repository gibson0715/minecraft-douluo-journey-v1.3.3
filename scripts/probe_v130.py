# -*- coding: utf-8 -*-
"""V1.3.0 / v39 服务端探针：唐门秘境建筑、NPC、剧情链、Boss、奖励、采集、魂骨迁移/作弊、任务指引。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v39_tangmen.log"
lines = []
seq = [0]


def main():
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="gbk", errors="replace", bufsize=1)
    f = open(LOG, "w", encoding="utf-8")

    def reader():
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()
    threading.Thread(target=reader, daemon=True).start()

    start = time.time()
    while time.time() - start < 240 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")
    if not any("Done (" in l for l in lines):
        print("\n".join(lines[-50:]))
        p.kill()
        return 2
    time.sleep(2.5)

    failures = []

    def send(cmd, wait=0.4, show=False):
        idx = len(lines)
        if show:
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

    def cond_ok(cond, dim=None, wait=0.5):
        seq[0] += 1
        tag = "Q%d" % seq[0]
        pre = "execute in %s " % dim if dim else "execute "
        cmd = pre + ("unless " if cond.startswith("unless ") else "if ") + cond.replace("unless ", "", 1) + " run say CHK_" + tag
        send(cmd, wait)
        end = time.time() + 4.0
        while time.time() < end:
            if any(("CHK_" + tag) in l and "<--[HERE]" not in l for l in lines):
                return True
            time.sleep(0.12)
        return False

    def wait_say(text, timeout=4.0):
        end = time.time() + timeout
        while time.time() < end:
            if any(text in l for l in lines):
                return True
            time.sleep(0.15)
        return False

    def check(tag, cond, dim=None):
        ok = cond_ok(cond, dim)
        if ok:
            print("OK  ", tag)
        else:
            print("FAIL", tag, "|", cond)
            failures.append(tag + " | " + cond)
        return ok

    def wait_cond(cond, timeout=10.0, dim=None):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if cond_ok(cond, dim=dim, wait=0.35):
                return True
            time.sleep(0.35)
        return False

    def score(obj, who="v37bot"):
        out = send("scoreboard players get %s %s" % (who, obj), 0.28)
        m = re.search(r"has (-?\d+)", "\n".join(out))
        if not m:
            out = send("scoreboard players get %s %s" % (who, obj), 0.45)
            m = re.search(r"has (-?\d+)", "\n".join(out))
        return int(m.group(1)) if m else None

    def count_item(cmd):
        seq[0] += 1
        tag = "C%d" % seq[0]
        send("execute store result score #%s v39probe run clear v37bot minecraft:snowball{CustomModelData:%d} 0" % (tag, cmd), 0.35)
        out = send("scoreboard players get #%s v39probe" % tag, 0.35)
        m = re.search(r"has (-?\d+)", "\n".join(out))
        return int(m.group(1)) if m else None

    def guide_line():
        for _ in range(2):
            out = send("douluo_guide v37bot", 0.5)
            for l in out:
                if "[任务指引]" in l:
                    return l
            time.sleep(0.2)
        return ""

    def expect_guide(tag, must=(), forbid=()):
        line = guide_line()
        ok = all(m in line for m in must) and not any(x in line for x in forbid)
        if ok:
            print("OK  ", tag, "|", line.split("[任务指引]")[-1].strip()[:140])
        else:
            print("FAIL", tag, "|", line)
            failures.append("guide " + tag + " | " + line)
        return line

    # 等待主线程空闲
    for _ in range(120):
        send("say PING_START", 0.3)
        if any("PING_START" in l for l in lines):
            break
        time.sleep(1.0)
    print("main thread responsive:", any("PING_START" in l for l in lines))
    time.sleep(1.0)
    send("say PING2", 0.5)

    # ---- 1) 加载错误检查 ----
    bad_keys = ("Couldn't load", "Failed to load function", "Unknown function", "Parsing error",
                "Could not parse", "Invalid argument", "Failed to load loot table", "Missing loot table",
                "Unknown loot table", "Error executing function")
    bad = [l for l in lines if any(k in l for k in bad_keys)]
    # 排除已知无关 mod 警告
    bad = [l for l in bad if "douluo" in l or "tangmen" in l or "Failed to load function" in l or "Parsing" in l or "loot table" in l]
    if bad:
        failures.append("load/parse errors")
        print("LOAD ERRORS:")
        for l in bad[:30]:
            print("  ", l)
    else:
        print("OK   no datapack/tangmen load errors")

    # ---- 2) 假玩家与初始化 ----
    send("forceload add -16 -16 16 16", 0.3)
    send("forceload add 1330 -1690 1360 -1655", 0.3)
    send("fill -16 100 -16 16 100 16 minecraft:stone", 0.3)
    send("fill 1335 71 -1685 1355 71 -1665 minecraft:stone_bricks", 0.4)  # 测试世界天斗城工坊街落脚平台
    send("setworldspawn 0 101 0", 0.2)
    send("player v37bot spawn", 1.5)
    t0 = time.time()
    while time.time() - t0 < 15 and not any("v37bot joined the game" in l for l in lines):
        time.sleep(0.3)
    time.sleep(2.0)
    send("scoreboard players set v37bot dl_joined 1", 0.4)
    send("gamemode creative v37bot", 0.4)
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.4)
    send("kill @e[type=minecraft:item]", 0.25)
    send("clear v37bot", 0.4)
    send("effect clear v37bot", 0.3)
    send("tag v37bot remove dl_probe_v37", 0.1)
    time.sleep(1.2)
    check("BOT_ALIVE", "entity @a[name=v37bot]")

    # Boss 竞技场斗兽场围墙（V1.3.1：tick 分帧自动建造，约 2~3 秒完成；半径 75 / 高 60：y=26..85）
    ok = wait_cond("block 0 85 76 minecraft:sea_lantern", timeout=25, dim="douluo:boss_arena")
    if ok:
        print("OK   ARENA_WALL_CROWN")
    else:
        print("FAIL ARENA_WALL_CROWN | block 0 85 76 sea_lantern")
        failures.append("arena wall crown")
    check("ARENA_WALL_BASE", "block 0 26 76 minecraft:polished_blackstone_bricks", "douluo:boss_arena")
    check("ARENA_WALL_MID", "block 0 50 75 minecraft:polished_blackstone_bricks", "douluo:boss_arena")
    check("ARENA_WALL_BAND", "block 0 52 75 minecraft:chiseled_polished_blackstone", "douluo:boss_arena")
    send("scoreboard objectives add v39probe dummy", 0.3)
    for ln in ("dl_awakened", "dl_power", "dl_rings", "dl_bone", "dl_story", "dl_seagod", "dl_seagod_affinity",
               "dl_seagod_p", "dl_seagod_t", "dl_shalu_kills", "dl_tm_story", "dl_tm_fight", "dl_tm_harvest",
               "dl_sb_q0", "dl_sb_q1", "dl_sb_q2", "dl_sb_q3", "dl_sb_q4", "dl_sb_q5",
               "dl_sb_a0", "dl_sb_a1", "dl_sb_a2", "dl_sb_a3", "dl_sb_a4", "dl_sb_a5",
               "dl_sb_migrated", "dl_forge_lv", "dl_forge_exp", "dl_alch_lv", "dl_alch_exp", "dl_herb_mask", "dl_tm_passive"):
        send("scoreboard players add v37bot %s 0" % ln, 0.05)
    send("scoreboard players set v37bot dl_awakened 1", 0.2)
    send("scoreboard players set v37bot dl_power 70", 0.2)
    send("scoreboard players set v37bot dl_rings 1", 0.2)
    send("scoreboard players set v37bot dl_story 15", 0.2)
    send("tag v37bot add dl_killing_domain", 0.1)
    send("tag v37bot add dl_killing_domain_awakened", 0.1)

    # 先让假玩家进入唐门秘境触发建筑生成（等待分帧建造完成：轮询 #tm_built；保持玩家在秘境内以加载区块）
    send("execute in douluo:tangmen_realm run tp v37bot 0.5 -16 24.5", 0.5)
    t0 = time.time()
    built_ok = False
    while time.time() - t0 < 90:
        out_b = send("scoreboard players get #tm_built dl_tm_built", 0.4)
        if any("has 1" in l for l in out_b) and any("dl_tm_built" in l for l in out_b):
            built_ok = True
            break
        time.sleep(0.5)
    print("tangmen build finished:", built_ok, "in", round(time.time() - t0, 1), "s")
    time.sleep(1.5)
    build_bad = [l for l in lines if ("Unknown block type" in l or "That position is not loaded" in l)]
    if build_bad:
        print("FAIL tangmen build errors:", len(build_bad))
        for l in build_bad[:12]:
            print("   |", l[:240])
        failures.append("tangmen build errors")
    else:
        print("OK   tangmen build clean")

    # ---- 3) 唐门秘境建筑与实体 ----
    check("BLOCK_RUINS_PATH", "block 0 -17 0 minecraft:polished_andesite", "douluo:tangmen_realm")
    check("BLOCK_RUINS_HALL_WALL", "block -18 -10 -26 minecraft:dark_oak_log", "douluo:tangmen_realm")
    check("BLOCK_RUINS_GATE", "block -35 -13 -33 minecraft:dark_oak_log", "douluo:tangmen_realm")
    check("BLOCK_ARENA_CENTER", "block -56 -17 -56 minecraft:polished_blackstone_bricks", "douluo:tangmen_realm")
    check("BLOCK_ARENA_WALL", "block -56 -13 -74 minecraft:polished_blackstone_bricks", "douluo:tangmen_realm")
    check("BLOCK_GARDEN_CENTER", "block 56 -17 56 minecraft:sea_lantern", "douluo:tangmen_realm")
    check("BLOCK_GARDEN_WALL", "block 34 -14 32 minecraft:stone_bricks", "douluo:tangmen_realm")
    check("BLOCK_ARENA_WALL_60", "block -56 40 -74 minecraft:chiseled_polished_blackstone", "douluo:tangmen_realm")
    check("BLOCK_ARENA_WALL_TOP", "block -56 43 -74 minecraft:chiseled_polished_blackstone", "douluo:tangmen_realm")
    check("BLOCK_GARDEN_WALL_60", "block 34 40 32 minecraft:polished_blackstone", "douluo:tangmen_realm")
    check("BLOCK_GARDEN_WALL_TOP", "block 34 43 32 minecraft:chiseled_polished_blackstone", "douluo:tangmen_realm")
    check("ADV_TANGMEN_ENTER", "entity @a[name=v37bot,advancements={douluo:gameplay/tangmen/enter=true}]")
    check("DEFOREST_WATER", "block 55 -17 56 minecraft:water", "douluo:tangmen_realm")
    check("DEFOREST_MAGMA_OR_HOT", "block 57 -17 56 minecraft:magma_block", "douluo:tangmen_realm")
    check("NPC_KEEPER", "entity @e[type=minecraft:marker,tag=dl_story_tangmen_keeper,tag=dl_v130]", "douluo:tangmen_realm")
    check("NPC_KEEPER_MODEL", "entity @e[type=minecraft:item_display,tag=dl_story_model_tangmen_keeper,tag=dl_v130]", "douluo:tangmen_realm")
    ok = wait_cond("entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,tag=dl_v130]", timeout=12, dim="douluo:tangmen_realm")
    print(("OK   NPC_DUGU" if ok else "FAIL NPC_DUGU | entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,tag=dl_v130]"))
    if not ok:
        failures.append("NPC_DUGU | entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,tag=dl_v130]")
    check("NPC_DUGU_MODEL", "entity @e[type=minecraft:item_display,tag=dl_story_model_dugu_garden,tag=dl_v130]", "douluo:tangmen_realm")
    check("DECOR_HAS_TEXTS", "entity @e[type=minecraft:text_display,tag=dl_tm_decor]", "douluo:tangmen_realm")
    check("DECOR_HAS_ITEMS", "entity @e[type=minecraft:item_display,tag=dl_tm_decor]", "douluo:tangmen_realm")
    send("function douluo:gameplay/tangmen/ensure_lou_gao", 0.5)
    check("NPC_LOU_GAO", "entity @e[type=minecraft:marker,tag=dl_story_lou_gao,tag=dl_v130]", "minecraft:overworld")
    check("NPC_LOU_GAO_MODEL", "entity @e[type=minecraft:item_display,tag=dl_story_model_lou_gao,tag=dl_v130]", "minecraft:overworld")

    # 回到主世界，开始任务指引检查
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.5)
    time.sleep(0.8)

    # ---- 4) 任务指引接入 ----
    send("scoreboard players set v37bot dl_tm_story 0", 0.15)
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.3)
    send("scoreboard players set v37bot dl_seagod 0", 0.15)
    send("tag v37bot remove dl_killing_domain", 0.1)
    expect_guide("GUIDE_SEAGOD_BEFORE", ("海神九考", "波塞西"))
    send("execute in douluo:tangmen_realm run tp v37bot 0.5 -16.0 26.5 180 0", 0.5)
    expect_guide("GUIDE_TM_0_IN_REALM", ("唐门工坊 · 初访", "楼高", "1345,72,-1673"))
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.3)
    send("scoreboard players set v37bot dl_tm_story 1", 0.15)
    expect_guide("GUIDE_TM_1", ("唐门工坊 · 前往秘境", "唐门·秘境令", "无坐标目标"))
    send("scoreboard players set v37bot dl_tm_story 2", 0.15)
    expect_guide("GUIDE_TM_2", ("唐门工坊 · 唐门试炼", "-56,-16,-56", "douluo:tangmen_realm"))
    send("scoreboard players set v37bot dl_tm_story 3", 0.15)
    expect_guide("GUIDE_TM_3", ("唐门工坊 · 冰火两仪眼", "独孤博", "67,-16,56"))
    send("scoreboard players set v37bot dl_tm_story 4", 0.15)
    expect_guide("GUIDE_TM_4", ("唐门工坊 · 药园守护兽", "56,-16,44"))
    send("scoreboard players set v37bot dl_tm_story 5", 0.15)
    send("scoreboard players set v37bot dl_seagod 10", 0.15)
    send("tag v37bot add dl_killing_domain", 0.1)
    send("tag v37bot add dl_killing_domain_awakened", 0.1)
    expect_guide("GUIDE_ALL_DONE", ("旅程 · 自由探索", "唐门秘境"))
    send("execute in douluo:tangmen_realm run tp v37bot 0.5 -16.0 26.5 180 0", 0.5)
    expect_guide("GUIDE_TM_5_IN_REALM", ("唐门工坊 · 自由经营", "C → 工坊"))
    send("tag v37bot remove dl_killing_domain", 0.1)
    send("tag v37bot remove dl_killing_domain_awakened", 0.1)

    # ---- 5) 剧情：楼高接委托 -> 唐门试炼 -> 奖励 ----
    send("clear v37bot", 0.3)
    send("scoreboard players set v37bot dl_tm_story 0", 0.15)
    send("scoreboard players set v37bot dl_tm_fight 0", 0.15)
    send("scoreboard players set v37bot dl_tm_harvest 0", 0.15)
    send("execute in minecraft:overworld run tp v37bot 1345.5 72 -1671.5 180 0", 0.8)
    t0 = time.time()
    while time.time() - t0 < 8:
        if score("dl_story_near") == 135:
            break
        time.sleep(0.4)
    check("SCAN_LOU_GAO_PROMPT", "score @a[name=v37bot,limit=1] dl_story_near matches 135")
    send("execute as v37bot run trigger dl_trigger set 135", 0.5)  # talk_lou_gao
    send("execute as v37bot run trigger dl_trigger set 136", 0.8)  # accept quest
    send("scoreboard players get v37bot dl_tm_story", 0.3)
    check("QUEST_ACCEPTED_STORY1", "score @a[name=v37bot,limit=1] dl_tm_story matches 1")
    print("     token/2330/2335/2201 counts:", count_item(2320), count_item(2330), count_item(2335), count_item(2201))
    check("QUEST_ACCEPTED_TOKEN", "entity @a[name=v37bot]") if count_item(2320) == 1 else failures.append("token count")
    if count_item(2320) != 1 or count_item(2330) != 4 or count_item(2335) != 1 or count_item(2201) != 30:
        failures.append("accept supplies counts wrong")
        print("FAIL accept supplies counts")
    else:
        print("OK   accept supplies counts")

    send("execute in douluo:tangmen_realm run tp v37bot 0.5 -16.0 20.5 180 0", 0.6)
    t0 = time.time()
    while time.time() - t0 < 8:
        if score("dl_story_near") == 137:
            break
        time.sleep(0.4)
    check("SCAN_KEEPER_PROMPT", "score @a[name=v37bot,limit=1] dl_story_near matches 137")
    send("execute as v37bot run trigger dl_trigger set 137", 0.4)  # keeper dialog
    send("execute as v37bot run trigger dl_trigger set 138", 1.0)  # start trial
    check("TRIAL_STORY2", "score @a[name=v37bot,limit=1] dl_tm_story matches 2")
    check("TRIAL_FIGHT1", "score @a[name=v37bot,limit=1] dl_tm_fight matches 1")
    check("TRIAL_BOSS_SPAWN", "entity @e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial]", "douluo:tangmen_realm")
    check("TRIAL_BOSS_MODEL", "entity @e[type=minecraft:item_display,tag=dl_boss_model_tangmen_trial]", "douluo:tangmen_realm")
    check("TRIAL_BOT_TELEPORTED", "entity @a[name=v37bot,distance=..4]", "douluo:tangmen_realm") if False else None
    send("execute in douluo:tangmen_realm positioned -45.5 -16 -56.5 if entity @a[name=v37bot,distance=..4] run say TRIAL_TP_OK", 0.4)
    if wait_say("TRIAL_TP_OK"):
        print("OK   TRIAL_BOT_TELEPORTED")
    else:
        print("FAIL TRIAL_BOT_TELEPORTED")
        failures.append("trial tp")
    out = send("execute in douluo:tangmen_realm run data get entity @e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial,limit=1] Health", 0.4)
    joined = "\n".join(out)
    if "19500" in joined:
        print("OK   TRIAL_BOSS_HP_19500 |", joined.strip().splitlines()[-1][:100])
    else:
        print("FAIL TRIAL_BOSS_HP_19500 |", joined[-200:])
        failures.append("trial boss hp")
    check("TRIAL_NOFLY_TAG", "entity @a[name=v37bot,tag=dl_nofly]")
    # Boss 技能函数人工触发（检查无命令错误）；bot 在 11 格外，再传近点测试一次
    send("execute in douluo:tangmen_realm as @e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial] at @s run function douluo:gameplay/tangmen/trial_volley", 0.4)
    send("execute in douluo:tangmen_realm as @e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial] at @s run function douluo:gameplay/tangmen/trial_blast", 0.4)
    send("execute in douluo:tangmen_realm run tp v37bot -55.0 -16.0 -56.0 90 0", 0.4)
    time.sleep(6.2)
    send("say TRIAL_ABILITY_TICK_OK", 0.3)
    send("execute as v37bot run trigger dl_trigger set 138", 0.8) if False else None
    # 奖励需要 boss 存在时 bot 仍在 tangmen：上面 teleport 仍在 realm；直接杀 Boss
    send("execute in douluo:tangmen_realm run kill @e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial]", 0.5)
    t0 = time.time()
    while time.time() - t0 < 8:
        if score("dl_tm_story") == 3:
            break
        time.sleep(0.4)
    check("TRIAL_REWARD_STORY3", "score @a[name=v37bot,limit=1] dl_tm_story matches 3")
    check("TRIAL_REWARD_FIGHT0", "score @a[name=v37bot,limit=1] dl_tm_fight matches 0")
    check("TRIAL_NOFLY_TAG_CLEARED", "unless entity @a[name=v37bot,tag=dl_nofly]")
    check("ADV_TANGMEN_TRIAL", "entity @a[name=v37bot,advancements={douluo:gameplay/tangmen/trial_win=true}]")
    c2431 = count_item(2431); c2310 = count_item(2310); c2331 = count_item(2331); c2201 = count_item(2201)
    print("     trial rewards 2431/2310/2331/2201:", c2431, c2310, c2331, c2201)
    if c2431 == 1 and c2310 == 1 and c2331 == 1 and (c2201 or 0) >= 110:
        print("OK   TRIAL_REWARDS")
    else:
        print("FAIL TRIAL_REWARDS")
        failures.append("trial rewards counts")
    check("TRIAL_REWARD_CLEANED_MODEL", "unless entity @e[type=minecraft:item_display,tag=dl_boss_model_tangmen_trial]", "douluo:tangmen_realm")
    send("execute in douluo:tangmen_realm positioned 2.5 -16 24.5 if entity @a[name=v37bot,distance=..4] run say TRIAL_RETURN_OK", 0.4)
    if wait_say("TRIAL_RETURN_OK"):
        print("OK   TRIAL_RETURN_TELEPORT")
    else:
        print("FAIL TRIAL_RETURN_TELEPORT")
        failures.append("trial return tp")

    # ---- 6) 药园：前往 -> 独孤博 -> 守护兽 -> 奖励 -> 采集 ----
    send("execute as v37bot run trigger dl_trigger set 139", 0.8)  # go_garden
    check("GARDEN_TRAVEL_STORY3", "score @a[name=v37bot,limit=1] dl_tm_story matches 3")
    send("execute in douluo:tangmen_realm positioned 38.5 -16 56.5 if entity @a[name=v37bot,distance=..4] run say GARDEN_TP_OK", 0.4)
    if wait_say("GARDEN_TP_OK"):
        print("OK   GARDEN_ARRIVAL_TP")
    else:
        print("FAIL GARDEN_ARRIVAL_TP")
        failures.append("garden tp")
    send("execute in douluo:tangmen_realm run tp v37bot 67.5 -16.0 58.5 0 0", 0.8)
    t0 = time.time()
    while time.time() - t0 < 8:
        if score("dl_story_near") == 140:
            break
        time.sleep(0.4)
    check("SCAN_DUGU_PROMPT", "score @a[name=v37bot,limit=1] dl_story_near matches 140")
    send("execute as v37bot run trigger dl_trigger set 140", 0.4)  # dugu talk
    send("execute as v37bot run trigger dl_trigger set 141", 1.0)  # start garden
    check("GARDEN_STORY4", "score @a[name=v37bot,limit=1] dl_tm_story matches 4")
    check("GARDEN_FIGHT2", "score @a[name=v37bot,limit=1] dl_tm_fight matches 2")
    check("GARDEN_BOSS_SPAWN", "entity @e[type=minecraft:ravager,tag=dl_boss_garden_guardian]", "douluo:tangmen_realm")
    check("GARDEN_BOSS_MODEL", "entity @e[type=minecraft:item_display,tag=dl_boss_model_garden_guardian]", "douluo:tangmen_realm")
    out = send("execute in douluo:tangmen_realm run data get entity @e[type=minecraft:ravager,tag=dl_boss_garden_guardian,limit=1] Health", 0.4)
    joined = "\n".join(out)
    if "24650" in joined:
        print("OK   GARDEN_BOSS_HP_24650 |", joined.strip().splitlines()[-1][:100])
    else:
        print("FAIL GARDEN_BOSS_HP_24650 |", joined[-200:])
        failures.append("garden boss hp")
    check("GARDEN_NOFLY_TAG", "entity @a[name=v37bot,tag=dl_nofly]")
    send("execute in douluo:tangmen_realm as @e[type=minecraft:ravager,tag=dl_boss_garden_guardian] at @s run function douluo:gameplay/tangmen/garden_mist", 0.4)
    send("execute in douluo:tangmen_realm as @e[type=minecraft:ravager,tag=dl_boss_garden_guardian] at @s run function douluo:gameplay/tangmen/garden_burst", 0.4)
    send("execute in douluo:tangmen_realm run tp v37bot 55.0 -16.0 45.0 0 0", 0.4)
    time.sleep(4.5)
    send("execute in douluo:tangmen_realm run kill @e[type=minecraft:ravager,tag=dl_boss_garden_guardian]", 0.5)
    t0 = time.time()
    while time.time() - t0 < 8:
        if score("dl_tm_story") == 5:
            break
        time.sleep(0.4)
    check("GARDEN_REWARD_STORY5", "score @a[name=v37bot,limit=1] dl_tm_story matches 5")
    check("GARDEN_REWARD_FIGHT0", "score @a[name=v37bot,limit=1] dl_tm_fight matches 0")
    check("GARDEN_NOFLY_TAG_CLEARED", "unless entity @a[name=v37bot,tag=dl_nofly]")
    check("ADV_TANGMEN_GARDEN", "entity @a[name=v37bot,advancements={douluo:gameplay/tangmen/garden_win=true}]")
    boxes = count_item(2431); herbs = [count_item(x) for x in (2332, 2333, 2334, 2220, 2335, 2330)]
    print("     garden rewards boxes/2332/2333/2334/2220/2335/2330:", boxes, herbs)
    if boxes == 3 and all(x and x >= 1 for x in herbs[:5]) and herbs[5] == 4:
        print("OK   GARDEN_REWARDS")
    else:
        print("FAIL GARDEN_REWARDS")
        failures.append("garden rewards counts")
    check("GARDEN_REWARD_CLEANED_MODEL", "unless entity @e[type=minecraft:item_display,tag=dl_boss_model_garden_guardian]", "douluo:tangmen_realm")
    send("execute in douluo:tangmen_realm positioned 38.5 -16 56.5 if entity @a[name=v37bot,distance=..4] run say GARDEN_RETURN_OK", 0.4)
    if wait_say("GARDEN_RETURN_OK"):
        print("OK   GARDEN_RETURN_TELEPORT")
    else:
        print("FAIL GARDEN_RETURN_TELEPORT")
        failures.append("garden return tp")

    # 药园周期采集
    send("execute as v37bot run trigger dl_trigger set 142", 0.7)
    h1 = score("dl_tm_harvest"); c1 = count_item(2330); w1 = count_item(2335)
    print("     harvest#1:", h1, c1, w1)
    if h1 and 590 <= h1 <= 600 and c1 == 9 and w1 == 5:
        print("OK   HARVEST_FIRST")
    else:
        print("FAIL HARVEST_FIRST")
        failures.append("harvest first")
    send("execute as v37bot run trigger dl_trigger set 142", 0.7)
    h2 = score("dl_tm_harvest"); c2 = count_item(2330)
    if h2 and h2 <= h1 and c2 == 9:
        print("OK   HARVEST_COOLDOWN_BLOCKS")
    else:
        print("FAIL HARVEST_COOLDOWN_BLOCKS", h2, c2)
        failures.append("harvest cooldown")
    send("scoreboard players set v37bot dl_tm_harvest 0", 0.2)
    send("execute as v37bot run trigger dl_trigger set 142", 0.7)
    c3 = count_item(2330)
    if c3 == 14:
        print("OK   HARVEST_AFTER_COOLDOWN")
    else:
        print("FAIL HARVEST_AFTER_COOLDOWN", c3)
        failures.append("harvest after cooldown")

    # 离开秘境
    send("execute as v37bot run trigger dl_trigger set 143", 0.6)
    send("execute in minecraft:overworld positioned 1346.5 72 -1677.5 if entity @a[name=v37bot,distance=..4] run say LEAVE_OK", 0.4)
    if wait_say("LEAVE_OK"):
        print("OK   LEAVE_REALM_TP")
    else:
        print("FAIL LEAVE_REALM_TP")
        failures.append("leave tp")

    # ---- 7) 魂骨迁移与作弊函数 ----
    for i in range(6):
        send("scoreboard players set v37bot dl_sb_q%d 0" % i, 0.04)
        send("scoreboard players set v37bot dl_sb_a%d 0" % i, 0.04)
    send("scoreboard players set v37bot dl_bone 1", 0.1)
    send("scoreboard players set v37bot dl_sb_migrated 0", 0.1)
    time.sleep(1.2)
    q1 = score("dl_sb_q1"); a1 = score("dl_sb_a1"); mig = score("dl_sb_migrated")
    if q1 == 2 and a1 == 6 and mig == 1:
        print("OK   BONE_LEGACY_MIGRATION | q1=%s a1=%s migrated=%s" % (q1, a1, mig))
    else:
        print("FAIL BONE_LEGACY_MIGRATION", q1, a1, mig)
        failures.append("bone migration")

    send("execute as v37bot run function douluo:gameplay/tangmen/cheat_bones_max", 0.5)
    q0 = score("dl_sb_q0"); q5 = score("dl_sb_q5"); a5 = score("dl_sb_a5"); bone = score("dl_bone")
    if q0 == 4 and q5 == 4 and a5 == 2 and bone == 6:
        print("OK   CHEAT_BONES_MAX")
    else:
        print("FAIL CHEAT_BONES_MAX", q0, q5, a5, bone)
        failures.append("cheat bones max")
    send("execute as v37bot run function douluo:gameplay/tangmen/cheat_bones_reset", 0.4)
    if score("dl_sb_q0") == 0 and score("dl_bone") == 0:
        print("OK   CHEAT_BONES_RESET")
    else:
        print("FAIL CHEAT_BONES_RESET")
        failures.append("cheat bones reset")

    send("execute as v37bot run function douluo:gameplay/tangmen/cheat_workshop_lv10", 0.4)
    if score("dl_forge_lv") == 10 and score("dl_alch_lv") == 10:
        print("OK   CHEAT_WORKSHOP_LV10")
    else:
        print("FAIL CHEAT_WORKSHOP_LV10")
        failures.append("cheat workshop")

    send("execute as v37bot run function douluo:gameplay/tangmen/cheat_trial_win", 0.4)
    if score("dl_tm_story") == 3:
        print("OK   CHEAT_TRIAL_WIN")
    else:
        print("FAIL CHEAT_TRIAL_WIN")
        failures.append("cheat trial win")
    send("execute as v37bot run function douluo:gameplay/tangmen/cheat_garden_win", 0.4)
    if score("dl_tm_story") == 5:
        print("OK   CHEAT_GARDEN_WIN")
    else:
        print("FAIL CHEAT_GARDEN_WIN")
        failures.append("cheat garden win")

    gold_before = count_item(2201) or 0
    send("execute as v37bot run function douluo:gameplay/tangmen/cheat_unlock", 0.6)
    gold_after = count_item(2201) or 0
    if score("dl_tm_story") == 5 and score("dl_herb_mask") == 31 and score("dl_tm_passive") == 7 and gold_after > gold_before:
        print("OK   CHEAT_UNLOCK | gold %s -> %s" % (gold_before, gold_after))
    else:
        print("FAIL CHEAT_UNLOCK", score("dl_herb_mask"), score("dl_tm_passive"), gold_before, gold_after)
        failures.append("cheat unlock")

    # ---- 7.5) V1.3.0 修为体系：FTB 任务经验 1:1 转修为（qt_exp_N → gain_award → 升级结算） ----
    send("scoreboard players set v37bot dl_power 5", 0.15)
    send("scoreboard players set v37bot dl_rings 0", 0.15)
    send("scoreboard players set v37bot dl_exp 0", 0.15)
    send("execute as v37bot run function douluo:gameplay/train/refresh", 0.35)
    need5 = score("dl_exp_need")
    send("execute as v37bot run function douluo:gameplay/train/qt_exp_60", 0.6)
    p_after = score("dl_power"); e_after = score("dl_exp")
    # 5 级起 need 依次 10/11/12/13/14，恰好 60 修为升到 10 级（魂环上限 cap=10 封顶）
    if need5 == 10 and p_after == 10 and e_after == 0:
        print("OK   CULTIVATION_QT_EXP_60 | need5=%s -> power=%s exp=%s" % (need5, p_after, e_after))
    else:
        print("FAIL CULTIVATION_QT_EXP_60", need5, p_after, e_after)
        failures.append("cultivation qt_exp_60")
    # gain_award 溢出保留：3 级起 need=8+? （3 + 0 + 5 = 8），给 5 修为不满一级 → exp 保留 5
    send("scoreboard players set v37bot dl_power 3", 0.15)
    send("scoreboard players set v37bot dl_rings 0", 0.15)
    send("scoreboard players set v37bot dl_exp 0", 0.15)
    send("scoreboard players set #gain_award dl_tmp 5", 0.15)
    send("execute as v37bot run function douluo:gameplay/train/gain_award", 0.5)
    p3 = score("dl_power"); e3 = score("dl_exp")
    if p3 == 3 and e3 == 5:
        print("OK   CULTIVATION_AWARD_EXP_KEPT | power=%s exp=%s" % (p3, e3))
    else:
        print("FAIL CULTIVATION_AWARD_EXP_KEPT", p3, e3)
        failures.append("cultivation award exp kept")
    # 溢出保留：exp 已 5，再给 3 → 触发一次升级（need 8）→ power 4，exp 0+? -> 5+3=8 → 升到 4 级，exp=0
    send("scoreboard players set #gain_award dl_tmp 3", 0.15)
    send("execute as v37bot run function douluo:gameplay/train/gain_award", 0.5)
    p4 = score("dl_power"); e4 = score("dl_exp")
    if p4 == 4 and e4 == 0:
        print("OK   CULTIVATION_LEVELUP_BY_AWARD | power=%s exp=%s" % (p4, e4))
    else:
        print("FAIL CULTIVATION_LEVELUP_BY_AWARD", p4, e4)
        failures.append("cultivation levelup by award")
    # FTB 唐门章节奖励函数（command 奖励调用入口）；先清空背包，避免前序 cheat_unlock 塞满背包导致 give 掉落到地面
    send("clear v37bot", 0.4)
    send("kill @e[type=minecraft:item]", 0.25)
    g0 = count_item(2201) or 0
    send("execute as v37bot run function douluo:gameplay/tangmen/ftb_enter", 0.5)
    g1 = count_item(2201) or 0
    if g1 == g0 + 20:
        print("OK   FTB_TANGMEN_REWARD_FN | gold %s -> %s" % (g0, g1))
    else:
        print("FAIL FTB_TANGMEN_REWARD_FN", g0, g1)
        failures.append("ftb tangmen reward fn")
    # 恢复探针身份数值（避免影响后续日志扫描/模组属性计算报错）
    send("scoreboard players set v37bot dl_power 70", 0.15)
    send("scoreboard players set v37bot dl_rings 1", 0.15)
    send("scoreboard players set v37bot dl_exp 0", 0.15)

    # 旧魂骨匣重铸 / 碎片融合等模组逻辑通过服务器日志确认无异常；同时检查模组是否成功加载
    mod_errors = [l for l in lines if ("douluo-ui" in l.lower() or "TangmenManager" in l or "SoulBoneManager" in l or "ProfessionManager" in l)
                  and ("exception" in l.lower() or "error" in l.lower() or "crash" in l.lower())]
    if mod_errors:
        print("MOD ERRORS:")
        for l in mod_errors[:15]:
            print("  ", l)
        failures.append("mod errors")
    else:
        print("OK   no Douluo mod runtime errors in log")

    # 完整日志错误扫描
    runtime_bad = [l for l in lines if any(k in l for k in bad_keys) and ("tangmen" in l or "douluo" in l or "function" in l.lower() or "loot" in l.lower())]
    if runtime_bad:
        print("RUNTIME COMMAND ERRORS:")
        for l in runtime_bad[:25]:
            print("  ", l)
        failures.append("runtime command errors")
    else:
        print("OK   no runtime command errors")

    try:
        send("stop", 0.8)
        p.wait(timeout=20)
    except Exception:
        p.kill()
    f.close()
    print("=" * 60)
    print("FAILURES:", len(failures))
    for x in failures:
        print(" -", x)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())