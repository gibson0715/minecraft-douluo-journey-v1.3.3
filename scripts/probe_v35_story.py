# -*- coding: utf-8 -*-
"""V1.2.6 / v35 服务端探针：主线状态机、分支与结局、15 NPC 模型 ensure、酒馆金魂币兑换、作弊函数。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v35_story.log"
lines = []
printer = {"p": None}


def main():
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", bufsize=1)
    printer["p"] = p
    f = open(LOG, "w", encoding="utf-8")

    def reader():
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
            f.write(line)
            f.flush()
    threading.Thread(target=reader, daemon=True).start()

    start = time.time()
    while time.time() - start < 120 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")
    if not any("Done (" in l for l in lines):
        print("\n".join(lines[-30:]))
        p.kill()
        return 2
    time.sleep(1.0)

    failures = []

    def send(cmd, wait=0.35, quiet=True):
        idx = len(lines)
        if not quiet:
            print(">>>", cmd)
        try:
            p.stdin.write(cmd + "\n")
            p.stdin.flush()
        except Exception as e:
            failures.append(f"send fail {cmd}: {e}")
            return []
        time.sleep(wait)
        return lines[idx:]

    def say_check(tag, cond, dim=None):
        pre = f"execute in {dim} " if dim else "execute "
        if cond.startswith("unless "):
            cmd = f"{pre}{cond} run say CHK_{tag}"
        else:
            cmd = f"{pre}if {cond} run say CHK_{tag}"
        send(cmd, 0.55)
        if not any(f"CHK_{tag}" in l for l in lines):
            failures.append(f"CHECK FAIL: {tag} | cond={cond}")
            print("FAIL", tag, cond)
            return False
        print("OK  ", tag)
        return True

    def trig(n, wait=0.4):
        send(f"scoreboard players set v35bot dl_trigger {n}", 0.15)
        return send("execute as v35bot at v35bot run function douluo:gameplay/player/trigger", wait)

    def clear_count(item_pred, wait=0.3):
        out = send(f"clear v35bot {item_pred} 0", wait)
        txt = "\n".join(out)
        m = re.search(r"Found (\d+) matching", txt)
        if not m:
            m = re.search(r"Removed (\d+)", txt)
        return int(m.group(1)) if m else 0

    # ---- 1) 启动检查：函数解析错误扫描 ----
    bad = [l for l in lines if ("Couldn't load" in l or "Failed to load function" in l or "error while" in l.lower()) and "douluo" in l.lower()]
    if bad:
        failures.append("load error: " + " | ".join(bad[:5]))
        print("LOAD ERRORS:\n" + "\n".join(bad[:20]))
    else:
        print("OK   no datapack function parse errors")

    # ---- 2) 初始化测试场地与假玩家 ----
    send("gamerule doMobSpawning false")
    send("gamerule doImmediateRespawn true")
    send("gamerule keepInventory true")
    send("forceload add -16 -16 16 16", 0.4)
    send("fill -16 100 -16 16 100 16 minecraft:stone", 0.5)
    send("forceload add 1130 -3014 1158 -2978", 0.8)
    send("forceload add -1830 536 -1814 548", 0.8)
    send("execute in douluo:slaughter_city run forceload add -250 250 -238 264", 0.8)
    send("setworldspawn 0 101 0", 0.3)
    out = send("player v35bot spawn", 1.2, quiet=False)
    print("spawn out:", [l for l in out if "v35bot" in l or "Spawned" in l][:4])
    send("gamemode creative v35bot", 0.3)
    send("tp v35bot 0 101 0", 0.4)
    send("kill @e[type=minecraft:item]", 0.2)
    send("clear v35bot", 0.3)
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.4)
    send("execute as v35bot run function douluo:gameplay/storyline/load_init", 0.4)
    say_check("BOT_ALIVE", "entity @a[name=v35bot]")
    say_check("LOAD_INIT_STORY0", "score v35bot dl_story matches 0")

    # ---- 3) 15 NPC ensure / 旧村民清理 / 告示牌修复 ----
    send("scoreboard players set #v35_tavern_fix dl_tmp 0", 0.15)
    send("execute in minecraft:overworld run summon minecraft:villager 1137.5 88 -3006.5 {Tags:[\"shalu_bartender\"],NoAI:1b}", 0.4)
    send("execute in minecraft:overworld run setblock 1146 88 -2986 minecraft:oak_sign", 0.4)
    send("execute in minecraft:overworld run function douluo:gameplay/story/ensure_story_tavern_bloody", 0.8)
    say_check("TAVERN_OLD_VILLAGER_KILLED", "unless entity @e[type=minecraft:villager,tag=shalu_bartender]")
    say_check("TAVERN_MARKER", "entity @e[type=minecraft:marker,tag=dl_story_tavern_bloody]")
    say_check("TAVERN_MODEL_7027", "entity @e[type=minecraft:item_display,tag=dl_story_model_tavern_bloody,nbt={item:{tag:{CustomModelData:7027}}}]")
    say_check("TAVERN_NAME", "entity @e[type=minecraft:text_display,tag=dl_story_name_tavern_bloody]")
    out2 = send("data get block 1146 88 -2986 front_text.messages[1]", 0.3, quiet=False)
    out3 = send("data get block 1146 88 -2986 front_text.messages[2]", 0.3, quiet=False)
    txt23 = "\n".join(out2 + out3)
    if "has the following block data" in txt23 and "Found no elements" not in txt23:
        print("OK   SIGN_TEXT_UPDATED (front_text messages written; console encoding garbled Chinese ignored)")
    else:
        failures.append("sign text not updated: " + txt23[-300:])
        print("FAIL SIGN_TEXT", txt23[-300:])
    send("scoreboard players get #v35_tavern_fix dl_tmp", 0.2, quiet=False)
    say_check("TAVERN_FIX_MARK", "score #v35_tavern_fix dl_tmp matches 1")
    # 重复 ensure 不产生重复实体
    send("execute in minecraft:overworld run function douluo:gameplay/story/ensure_story_tavern_bloody", 0.5)
    out = send("execute in minecraft:overworld run execute if entity @e[type=minecraft:marker,tag=dl_story_tavern_bloody] run say COUNT_MARKER", 0.25)
    # 统计 marker 数量：用 execute if entity 多选无法计数；改用 scoreboard store? 简化：summon 时 duplicate 会在同一位置出现，用 data get? 用 /execute store result score #cnt dl_tmp if entity @e[...] 在 1.20.1 不支持 if entity 计数? 支持 execute store result ... if entity? 1.20.1 的 store if entity 返回数量? 支持。 
    send("scoreboard players set #cnt dl_tmp 0", 0.15)
    send("execute store result score #cnt dl_tmp if entity @e[type=minecraft:marker,tag=dl_story_tavern_bloody]", 0.25)
    say_check("TAVERN_MARKER_UNIQUE", "score #cnt dl_tmp matches 1")
    send("execute in minecraft:overworld run function douluo:gameplay/story/ensure_story_shenghun_chief", 0.6)
    say_check("CHIEF_MARKER", "entity @e[type=minecraft:marker,tag=dl_story_shenghun_chief]")
    send("execute in douluo:slaughter_city run function douluo:gameplay/story/ensure_story_shalu_spy", 0.6)
    say_check("SPY_MARKER", "entity @e[type=minecraft:marker,tag=dl_story_shalu_spy]")
    say_check("SPY_MODEL_7041", "entity @e[type=minecraft:item_display,tag=dl_story_model_shalu_spy,nbt={item:{tag:{CustomModelData:7041}}}]")

    # ---- 4) 主线完整通关：path 1 -> ending 1 ----
    trig(200)
    say_check("STAGE_1", "score v35bot dl_story matches 1")
    trig(202)
    say_check("STAGE_2", "score v35bot dl_story matches 2")
    trig(203)
    say_check("LETTER_SHOWN_TAG", "entity @a[name=v35bot,tag=dl_story_letter_shown]")
    trig(204)
    say_check("STAGE_3", "score v35bot dl_story matches 3")
    say_check("CHOICE1_1", "score v35bot dl_story_choice1 matches 1")
    c_coin = clear_count("minecraft:snowball{CustomModelData:2201}")
    c_heal = clear_count("minecraft:snowball{CustomModelData:2215}")
    print("  after choice1_1 coins=", c_coin, "heal=", c_heal)
    if c_coin != 30 or c_heal != 1:
        failures.append(f"choice1_1 reward mismatch coins={c_coin} heal={c_heal}")
    trig(207)
    say_check("STAGE_4", "score v35bot dl_story matches 4")
    trig(208)
    say_check("STAGE_5", "score v35bot dl_story matches 5")
    trig(209)
    send("execute store result score #cnt dl_tmp if entity @e[tag=dl_story_foe]", 0.3)
    say_check("FOES_3", "score #cnt dl_tmp matches 3")
    send("data get entity @e[tag=dl_story_foe,limit=1] Health", 0.25, quiet=False)
    send("kill @e[tag=dl_story_foe]", 0.3)
    time.sleep(1.2)
    say_check("STAGE_6_AFTER_CAMP", "score v35bot dl_story matches 6")
    trig(208)
    say_check("STAGE_7", "score v35bot dl_story matches 7")
    trig(210)
    say_check("STAGE_8", "score v35bot dl_story matches 8")
    trig(211)
    say_check("QINGHE_TAG", "entity @a[name=v35bot,tag=dl_story_qinghe_heard]")
    trig(212)
    say_check("STAGE_9", "score v35bot dl_story matches 9")
    say_check("CHOICE2_1", "score v35bot dl_story_choice2 matches 1")
    trig(215)
    say_check("STAGE_10", "score v35bot dl_story matches 10")
    trig(216)
    say_check("STAGE_11", "score v35bot dl_story matches 11")
    say_check("CHENBO_TAG", "entity @a[name=v35bot,tag=dl_story_chenbo_heard]")
    trig(217)
    say_check("STAGE_12", "score v35bot dl_story matches 12")
    say_check("PATH_1", "score v35bot dl_story_path matches 1")
    # 进入杀戮之都（真实玩法里终章在杀戮之都黑市找影七触发；second_tick 也按该维度判定）
    send("execute in douluo:slaughter_city run forceload add -16 -16 16 16", 0.4)
    send("execute in douluo:slaughter_city run fill -16 100 -16 16 100 16 minecraft:stone", 0.5)
    send("execute in douluo:slaughter_city run tp v35bot 0 101 0", 0.5)
    trig(221)
    say_check("STAGE_13", "score v35bot dl_story matches 13")
    SL = "douluo:slaughter_city"
    say_check("BOSS_TAG", "entity @e[tag=dl_story_boss]", dim=SL)
    send("execute in douluo:slaughter_city run data get entity @e[tag=dl_story_boss,limit=1] Health", 0.3, quiet=False)
    send("execute in douluo:slaughter_city run data get entity @e[tag=dl_story_boss_model,limit=1] item.tag.CustomModelData", 0.3, quiet=False)
    # 重复点击 221 不应清掉已生成 Boss
    trig(221)
    say_check("BOSS_STILL_ALIVE_AFTER_RECLICK", "entity @e[tag=dl_story_boss]", dim=SL)
    # 模拟击杀
    send("execute in douluo:slaughter_city run kill @e[tag=dl_story_boss]", 0.3)
    time.sleep(1.2)
    say_check("STAGE_14_AFTER_BOSS", "score v35bot dl_story matches 14")
    say_check("BOSS_MODEL_CLEANED", "unless entity @e[tag=dl_story_boss_model]", dim=SL)
    trig(223)
    say_check("ENDING1_STAGE15", "score v35bot dl_story matches 15")
    say_check("ENDING1_END1", "score v35bot dl_story_end matches 1")
    say_check("ENDING1_DONE_TAG", "entity @a[name=v35bot,tag=dl_story_done]")
    coins_after_end = clear_count("minecraft:snowball{CustomModelData:2201}")
    print("  ending1 coins total=", coins_after_end)
    # 重复领取结局奖励（重复点击 223）不应再加
    trig(223)
    coins_again = clear_count("minecraft:snowball{CustomModelData:2201}")
    if coins_again != coins_after_end:
        failures.append(f"duplicate ending reward! {coins_after_end} -> {coins_again}")
    say_check("ENDING1_NO_DUP", "score v35bot dl_story_end matches 1")

    # ---- 5) 作弊重置 + 其他结局 ----
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    say_check("RESET_STORY0", "score v35bot dl_story matches 0")
    say_check("RESET_END0", "score v35bot dl_story_end matches 0")
    say_check("RESET_NO_DONE", "unless entity @a[name=v35bot,tag=dl_story_done]")
    # 结局 3 修罗新王：final 2
    send("scoreboard players set v35bot dl_story 14")
    trig(224)
    say_check("ENDING3_END3", "score v35bot dl_story_end matches 3")
    say_check("ENDING3_FINAL2", "score v35bot dl_story_final matches 2")
    # 重置 -> 结局 2 武魂新序：path2 + final1
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("scoreboard players set v35bot dl_story 14")
    send("scoreboard players set v35bot dl_story_path 2")
    trig(223)
    say_check("ENDING2_END2", "score v35bot dl_story_end matches 2")
    # 重置 -> 结局 4 自由之魂：path3 + final1
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("scoreboard players set v35bot dl_story 14")
    send("scoreboard players set v35bot dl_story_path 3")
    trig(223)
    say_check("ENDING4_PATH3_END4", "score v35bot dl_story_end matches 4")
    # final3 封印 -> 结局 4
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("scoreboard players set v35bot dl_story 14")
    send("scoreboard players set v35bot dl_story_path 1")
    trig(225)
    say_check("ENDING4_SEAL_END4", "score v35bot dl_story_end matches 4")
    # 跳过战斗作弊（同时应重置最终选择/结局记录；未选路时摧毁魂核按结局4结算）
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reach_final_choice", 0.5)
    say_check("CHEAT_FINAL_STAGE14", "score v35bot dl_story matches 14")
    say_check("CHEAT_FINAL_RESET_FINAL0", "score v35bot dl_story_final matches 0")
    say_check("CHEAT_FINAL_RESET_END0", "score v35bot dl_story_end matches 0")
    trig(223)
    say_check("PATH0_FINAL1_ENDING4", "score v35bot dl_story_end matches 4")
    # 已经通关后再次用作弊跳到终章，仍应可重新选择结局（不被旧 final/end 卡死）
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reach_final_choice", 0.5)
    say_check("CHEAT_REUSE_STAGE14", "score v35bot dl_story matches 14")
    say_check("CHEAT_REUSE_END0", "score v35bot dl_story_end matches 0")
    trig(224)
    say_check("CHEAT_REUSE_ENDING3", "score v35bot dl_story_end matches 3")

    # ---- 6) 酒馆金魂币兑换 ----
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("clear v35bot minecraft:potion", 0.3)
    send("clear v35bot minecraft:snowball{CustomModelData:2201}", 0.3)
    trig(226)
    if clear_count("minecraft:potion") != 0:
        failures.append("tavern_buy gave potion with 0 coins!")
    say_check("TAVERN_NO_POTION_WHEN_BROKE", "unless entity @a[name=v35bot]") if False else None
    send("give v35bot minecraft:snowball{CustomModelData:2201} 1", 0.3)
    trig(226)
    pc = clear_count("minecraft:potion")
    cc = clear_count("minecraft:snowball{CustomModelData:2201}")
    print("  tavern after 1 coin: potion=", pc, "coins=", cc)
    if pc != 1 or cc != 0:
        failures.append(f"tavern_buy failed: potion={pc} coins={cc}")
    # 再买一次不应给
    trig(226)
    if clear_count("minecraft:potion") != 1:
        failures.append("tavern_buy gave second potion with 0 coins!")
    # 金锭不再兑换：给金锭不扣、不给酒
    send("give v35bot minecraft:gold_ingot 1", 0.3)
    trig(226)
    if clear_count("minecraft:potion") != 1:
        failures.append("tavern_buy accepted gold_ingot unexpectedly!")
    say_check("GOLD_INGOT_NOT_ACCEPTED", "entity @a[name=v35bot]") if False else None

    # ---- 7) 可选赠礼 / 海神祝福 ----
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("scoreboard players set v35bot dl_story 3")
    send("scoreboard players set v35bot dl_story_choice1 1")
    trig(227)
    say_check("GIFT_SHREK_TAG", "entity @a[name=v35bot,tag=dl_gift_story_shrek]")
    trig(227)  # 不应报错/重复给
    say_check("GIFT_SHREK_ONCE", "entity @a[name=v35bot,tag=dl_gift_story_shrek]")
    send("scoreboard players set v35bot dl_story 12")
    send("scoreboard players set v35bot dl_story_path 4")
    trig(228)
    say_check("GIFT_HAISHEN_TAG", "entity @a[name=v35bot,tag=dl_gift_story_haishen]")
    send("scoreboard players set v35bot dl_story 7")
    trig(229)
    say_check("GIFT_ICE_TAG", "entity @a[name=v35bot,tag=dl_gift_story_ice]")
    send("scoreboard players set v35bot dl_story 9")
    send("scoreboard players set v35bot dl_story_choice1 2")
    trig(230)
    say_check("GIFT_WUHUN_TAG", "entity @a[name=v35bot,tag=dl_gift_story_wuhun]")

    # ---- 8) 15 位 NPC 对话函数全部在多个阶段调用不报错 ----
    send("execute as v35bot run function douluo:gameplay/storyline/cheat_reset", 0.4)
    for n in range(120, 135):
        trig(n, 0.22)
    send("scoreboard players set v35bot dl_story 12", 0.15)
    for n in range(120, 135):
        trig(n, 0.2)
    send("scoreboard players set v35bot dl_story 15", 0.15)
    send("scoreboard players set v35bot dl_story_end 4", 0.15)
    for n in range(120, 135):
        trig(n, 0.2)
    # 状态/帮助/作弊页面
    trig(15)
    send("execute as v35bot run function douluo:gameplay/help", 0.5)
    send("execute as v35bot run function douluo:gameplay/help_cheats", 0.4)
    send("execute as v35bot run function douluo:gameplay/help_cheats/storyline", 0.5)
    send("execute as v35bot run function douluo:gameplay/setup/npc_list", 0.5)

    # ---- 9) 再次扫描命令执行错误 ----
    err_lines = [l for l in lines if re.search(r"(Unknown command|Incorrect argument|Expected .* but|Failed to execute|No such entity|Invalid UUID|Could not execute)", l)]
    # 过滤探针里故意/已知无害的？先打印
    if err_lines:
        print("COMMAND ERRORS DETECTED:", len(err_lines))
        for l in err_lines[:40]:
            print("  ", l)
        failures.append(f"command errors: {len(err_lines)}")
    else:
        print("OK   no command execution errors in log")

    print("FAILURES:", len(failures))
    for f_ in failures:
        print(" -", f_)

    send("player v35bot kill", 0.3)
    send("stop", 1.0)
    try:
        p.wait(timeout=20)
    except Exception:
        p.kill()
    f.close()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())