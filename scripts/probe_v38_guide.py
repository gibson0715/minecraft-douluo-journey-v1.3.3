# -*- coding: utf-8 -*-
"""V1.2.8 / v37 服务端探针：任务指引状态机（全阶段）+ 海神/杀神隐藏进度 + 任务书加载检查。"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v37_guide.log"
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
    while time.time() - start < 150 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("server started:", any("Done (" in l for l in lines), "in", round(time.time() - start, 1), "s")
    if not any("Done (" in l for l in lines):
        print("\n".join(lines[-40:]))
        p.kill()
        return 2
    time.sleep(3.0)

    failures = []

    def send(cmd, wait=0.42, show=False):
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

    def cond_ok(cond, dim=None, wait=0.55):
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
        out = send("scoreboard players get v37bot %s" % obj, 0.3)
        m = re.search(r"has (-?\d+)", "\n".join(out))
        if not m:
            out = send("scoreboard players get v37bot %s" % obj, 0.45)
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

    def guide_line():
        for _ in range(2):
            out = send("douluo_guide v37bot", 0.55)
            for l in out:
                if "[任务指引]" in l:
                    return l
            time.sleep(0.2)
        return ""

    def expect_guide(tag, must=(), any_of=None, forbid=()):
        line = guide_line()
        ok = all(m in line for m in must)
        if any_of is not None:
            ok = ok and any(a in line for a in any_of)
        ok = ok and not any(x in line for x in forbid)
        if ok:
            print("OK  ", tag, "|", line.split("[任务指引]")[-1].strip()[:150])
        else:
            print("FAIL", tag, "|", line)
            failures.append("guide " + tag + " | " + line)
        return line

    def has_adv(tag, adv):
        seq[0] += 1
        q = "Q%d" % seq[0]
        send("execute if entity @a[name=v37bot,advancements={%s=true}] run say ADV_%s" % (adv, q), 0.38)
        ok = any(("ADV_" + q) in l for l in lines)
        if ok:
            print("OK  ", tag)
        else:
            print("FAIL", tag, "| advancement", adv)
            failures.append("adv " + tag + " | " + adv)
        return ok

    # 等待服务器主线程完全空闲
    for _ in range(90):
        send("say PING_START", 0.25)
        if any("PING_START" in l for l in lines):
            break
        time.sleep(0.8)
    print("main thread responsive:", any("PING_START" in l for l in lines))
    time.sleep(0.5)

    # ---- 1) 启动检查 ----
    bad = [l for l in lines if any(k in l for k in ("Couldn't load", "Failed to load function", "Unknown function",
                                                      "Parsing error", "Could not parse", "Invalid argument",
                                                      "Failed to load quest"))]
    bad_ftb = [l for l in lines if ("douluo_seagod" in l or "douluo_shalu" in l or "douluo_beast_codex" in l)
               and any(k in l.lower() for k in ("error", "fail", "exception", "parse"))]
    if bad or bad_ftb:
        failures.append("load/parse errors")
        print("LOAD ERRORS:")
        for l in (bad + bad_ftb)[:30]:
            print("  ", l)
    else:
        print("OK   no datapack/quest load errors")
    adv_errors = [l for l in lines if "advancement" in l.lower() and ("error" in l.lower() or "failed" in l.lower() or "couldn't" in l.lower())]
    if adv_errors:
        failures.append("advancement load errors")
        for l in adv_errors[:10]:
            print("  ", l)
    else:
        print("OK   no advancement load errors")

    # ---- 2) 假玩家与基础初始化 ----
    send("forceload add -16 -16 16 16", 0.3)
    send("fill -16 100 -16 16 100 16 minecraft:stone", 0.3)
    send("setworldspawn 0 101 0", 0.2)
    send("player v37bot spawn", 1.2)
    t0 = time.time()
    while time.time() - t0 < 15 and not any("v37bot joined the game" in l for l in lines):
        time.sleep(0.3)
    time.sleep(2.0)
    send("scoreboard players set v37bot dl_joined 1", 0.4)
    send("say PING_SPAWN", 0.8)
    send("gamemode creative v37bot", 0.4)
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.4)
    send("kill @e[type=minecraft:item]", 0.25)
    send("clear v37bot", 0.4)
    send("effect clear v37bot", 0.3)
    send("time set midnight", 0.25)
    send("weather clear", 0.25)
    time.sleep(1.2)  # 等服务端处理完首次传送/清包/区块加载，避免首条检测命令因主线程短暂排队而误报
    check("BOT_ALIVE", "entity @a[name=v37bot]")
    for ln in ("dl_awakened", "dl_power", "dl_rings", "dl_bone", "dl_story", "dl_seagod", "dl_seagod_affinity",
               "dl_seagod_p", "dl_seagod_t", "dl_shalu_kills"):
        send("scoreboard players add v37bot %s 0" % ln, 0.06)
    send("execute as v37bot run function douluo:gameplay/storyline/cheat_reset", 0.5)
    send("execute as v37bot run function douluo:gameplay/seagod/cheat_reset", 0.8)
    send("tag v37bot add dl_probe_v37", 0.1)

    # ---- 3) 新手引导 ----
    send("scoreboard players set v37bot dl_awakened 0", 0.12)
    send("scoreboard players set v37bot dl_rings 0", 0.12)
    send("scoreboard players set v37bot dl_power 0", 0.12)
    expect_guide("GUIDE_TUTORIAL_AWAKE", ("新手引导 · 武魂觉醒", "武魂觉醒石", "无坐标目标"))

    send("scoreboard players set v37bot dl_awakened 1", 0.12)
    send("scoreboard players set v37bot dl_power 5", 0.12)
    expect_guide("GUIDE_TUTORIAL_CULTIVATE", ("新手引导 · 修炼", "按 C", "5 / 10", "无坐标目标"))

    send("scoreboard players set v37bot dl_power 10", 0.12)
    expect_guide("GUIDE_TUTORIAL_FIRST_RING", ("新手引导 · 第一魂环", "星斗大森林外围", "712,67,-56", "minecraft:overworld"))

    send("scoreboard players set v37bot dl_rings 1", 0.12)

    # ---- 4) 主线全阶段 ----
    send("scoreboard players set v37bot dl_power 70", 0.1)
    expect_guide("GUIDE_STORY_0", ("主线 · 序章", "老杰克", "-1825,66,542"))

    send("scoreboard players set v37bot dl_story 1", 0.12)
    expect_guide("GUIDE_STORY_1", ("主线 · 第一章 血信", "阿七", "-1819,66,540"))

    send("scoreboard players set v37bot dl_story 2", 0.12)
    send("tag v37bot remove dl_story_letter_shown", 0.1)
    expect_guide("GUIDE_STORY_2A", ("主线 · 第二章 暗鳞名单", "解读", "-2085,68,253"))
    send("tag v37bot add dl_story_letter_shown", 0.1)
    expect_guide("GUIDE_STORY_2B", ("主线 · 第二章 暗鳞名单", "选择密函抄本的去向", "-2085,68,253"))
    send("tag v37bot remove dl_story_letter_shown", 0.1)

    send("scoreboard players set v37bot dl_story 3", 0.12)
    expect_guide("GUIDE_STORY_3", ("主线 · 第二章 星湖异动", "阿萝", "714,67,-56"))
    send("scoreboard players set v37bot dl_story 4", 0.12)
    expect_guide("GUIDE_STORY_4", ("主线 · 第二章 湖畔营地", "石伯", "1966,71,424", "接取清剿委托"))
    send("scoreboard players set v37bot dl_story 5", 0.12)
    expect_guide("GUIDE_STORY_5", ("主线 · 第二章 湖畔营地", "清剿目标：3 名蚀魂卫", "1966,71,424"))
    send("scoreboard players set v37bot dl_story 6", 0.12)
    expect_guide("GUIDE_STORY_6", ("主线 · 第二章 湖畔营地", "复命", "1966,71,424"))
    send("scoreboard players set v37bot dl_story 7", 0.12)
    expect_guide("GUIDE_STORY_7", ("主线 · 第三章 天斗暗潮", "秦岳", "1353,72,-1680"))

    send("scoreboard players set v37bot dl_story 8", 0.12)
    send("tag v37bot remove dl_story_qinghe_heard", 0.1)
    expect_guide("GUIDE_STORY_8A", ("主线 · 第三章 药庐失窃", "青禾", "598,84,-1693", "了解药庐失窃案"))
    send("tag v37bot add dl_story_qinghe_heard", 0.1)
    expect_guide("GUIDE_STORY_8B", ("主线 · 第三章 药庐失窃", "选择失窃证据的去向", "598,84,-1693"))
    send("tag v37bot remove dl_story_qinghe_heard", 0.1)

    send("scoreboard players set v37bot dl_story 9", 0.12)
    expect_guide("GUIDE_STORY_9", ("主线 · 第四章 教皇殿的阴影", "沈墨", "3572,72,1046"))
    send("scoreboard players set v37bot dl_story 10", 0.12)
    expect_guide("GUIDE_STORY_10", ("主线 · 第四章 真相揭示", "陈伯", "3589,101,896"))
    send("scoreboard players set v37bot dl_story 11", 0.12)
    expect_guide("GUIDE_STORY_11", ("主线 · 第四章 择路", "选择你要走的道路", "3589,101,896"))
    send("scoreboard players set v37bot dl_story 12", 0.12)
    expect_guide("GUIDE_STORY_12_CROSSDIM", ("主线 · 终章 腥红之核", "-244,40,257", "douluo:slaughter_city"))

    # ---- 5) 杀戮之都支线与杀神领域 ----
    send("execute in douluo:slaughter_city run tp v37bot 0 40 338", 0.5)
    send("tag v37bot remove dl_hundred", 0.08)
    send("tag v37bot remove dl_killing_domain", 0.08)
    send("tag v37bot remove dl_killing_domain_awakened", 0.08)
    send("scoreboard players set v37bot dl_shalu_kills 0", 0.12)
    send("scoreboard players set v37bot dl_story 3", 0.12)
    expect_guide("GUIDE_SHALU_WINS_0", ("支线 · 杀戮之都百胜", "0 / 100", "0,40,36", "douluo:slaughter_city"))
    send("scoreboard players set v37bot dl_shalu_kills 37", 0.12)
    expect_guide("GUIDE_SHALU_WINS_37", ("支线 · 杀戮之都百胜", "37 / 100", "0,40,36"))

    send("execute as v37bot at v37bot run function douluo:gameplay/shalu/hundred", 0.6)
    has_adv("ADV_SHALU_HUNDRED", "douluo:gameplay/shalu/hundred")
    expect_guide("GUIDE_SHALU_AWAKEN", ("支线 · 杀神领域觉醒", "唐晨", "0,18,-1250", "已获杀神领域 · 待觉醒"))

    send("execute as v37bot at v37bot run function douluo:gameplay/boss/reward_tang_chen", 0.6)
    has_adv("ADV_KILLING_DOMAIN_AWAKEN", "douluo:gameplay/shalu/killing_domain_awaken")
    expect_guide("GUIDE_SHALU_DONE_FALLBACK_STORY3", ("主线 · 第二章 星湖异动", "714,67,-56"))

    # ---- 6) 终局：海神九考引导 ----
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.35)
    send("scoreboard players set v37bot dl_awakened 1", 0.12)
    send("scoreboard players set v37bot dl_story 15", 0.12)
    send("scoreboard players set v37bot dl_rings 9", 0.12)
    send("scoreboard players set v37bot dl_bone 1", 0.12)
    send("scoreboard players set v37bot dl_power 69", 0.12)
    send("scoreboard players set v37bot dl_seagod 0", 0.12)
    expect_guide("GUIDE_ENDGAME_LV69", ("神位传承 · 海神九考", "69 / 70", "无坐标目标"))
    send("scoreboard players set v37bot dl_power 70", 0.12)
    expect_guide("GUIDE_ENDGAME_SEAGOD_START", ("神位传承 · 海神九考", "波塞西", "-3850,118,229", "海神岛 · 海神殿"))

    for l in send("execute as v37bot at v37bot run function douluo:gameplay/seagod/start", 0.8):
        if "ERROR" in l or "Unknown" in l:
            print("START OUT:", l)
    check("SEAGOD_START_SCORE1", "score v37bot dl_seagod matches 1")
    has_adv("ADV_SEAGOD_START", "douluo:gameplay/seagod/start")
    if not wait_cond("entity @a[name=v37bot,tag=dl_sg_t1]", 6.0, dim="douluo:seagod_realm"):
        failures.append("stage1 tag not set")
        print("FAIL stage1 tag")
    else:
        print("OK   stage1 tag")
    expect_guide("GUIDE_SEAGOD_T1", ("第1考 海神之光", "重压天梯", "5,13,18", "douluo:seagod_realm"))

    # 第一考：顶台
    send("execute in douluo:seagod_realm run tp v37bot 5 13 18", 0.3)
    wait_score("dl_seagod", 2, 6.0)
    has_adv("ADV_SEAGOD_TRIAL1", "douluo:gameplay/seagod/trial_1")
    expect_guide("GUIDE_SEAGOD_T2", ("第2考 环形封锁", "环形水道", "-30,-19,3"))

    # 第二考：终点
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t2]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage2 tag")
    else:
        failures.append("stage2 tag not set")
        print("FAIL stage2 tag")
    send("execute in douluo:seagod_realm run tp v37bot -30 -19 3", 0.3)
    wait_score("dl_seagod", 3, 6.0)
    has_adv("ADV_SEAGOD_TRIAL2", "douluo:gameplay/seagod/trial_2")

    # 第三考：进度 17 显示 + 59 触发通过
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t3]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage3 tag")
    else:
        failures.append("stage3 tag not set")
        print("FAIL stage3 tag")
    send("scoreboard players set v37bot dl_seagod_p 17", 0.15)
    expect_guide("GUIDE_SEAGOD_T3_PROGRESS", ("第3考 潮汐炼体", "沉银柱", "0,-19,-36"), any_of=("17 / 60", "18 / 60"))
    send("scoreboard players set v37bot dl_seagod_p 59", 0.25)
    wait_score("dl_seagod", 4, 6.0)
    has_adv("ADV_SEAGOD_TRIAL3", "douluo:gameplay/seagod/trial_3")

    # 第四考
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t4]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage4 tag")
    else:
        failures.append("stage4 tag not set")
        print("FAIL stage4 tag")
    if wait_cond("entity @e[type=minecraft:ravager,tag=dl_sg_t4_boss]", 6.0, dim="douluo:seagod_realm"):
        print("OK   t4 boss spawned")
    else:
        failures.append("t4 boss not spawned")
        print("FAIL t4 boss not spawned")
    expect_guide("GUIDE_SEAGOD_T4", ("第4考 巅峰鲨鲸之战", "邪魔虎鲸王", "6000 血", "36,-19,-4"))
    send("execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss]", 0.35)
    wait_score("dl_seagod", 5, 6.0)
    has_adv("ADV_SEAGOD_TRIAL4", "douluo:gameplay/seagod/trial_4")

    # 第五考
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t5]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage5 tag")
    else:
        failures.append("stage5 tag not set")
        print("FAIL stage5 tag")
    if wait_cond("entity @e[type=!minecraft:player,tag=dl_sg_guardian]", 6.0, dim="douluo:seagod_realm"):
        print("OK   guardian 1 spawned")
    else:
        failures.append("guardian 1 not spawned")
        print("FAIL guardian 1 not spawned")
    expect_guide("GUIDE_SEAGOD_T5", ("第5考 七圣柱守护者", "七圣柱广场", "0,-20,-11"))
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
    wait_score("dl_seagod", 6, 5.0)
    has_adv("ADV_SEAGOD_TRIAL5", "douluo:gameplay/seagod/trial_5")

    # 第六考
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t6]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage6 tag")
    else:
        failures.append("stage6 tag not set")
        print("FAIL stage6 tag")
    if wait_cond("entity @e[type=!minecraft:player,tag=dl_sg_bosai]", 6.0, dim="douluo:seagod_realm"):
        print("OK   bosai projection spawned")
    else:
        failures.append("bosai projection not spawned")
        print("FAIL bosai projection not spawned")
    send("scoreboard players set v37bot dl_seagod_t 17", 0.15)
    expect_guide("GUIDE_SEAGOD_T6_PROGRESS", ("第6考 坚持一炷香", "一炷香高台", "-36,-19,-24"), any_of=("17 / 60", "18 / 60"))
    send("scoreboard players set v37bot dl_seagod_t 59", 0.25)
    wait_score("dl_seagod", 7, 6.0)
    has_adv("ADV_SEAGOD_TRIAL6", "douluo:gameplay/seagod/trial_6")

    # 第七考
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t7]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage7 tag")
    else:
        failures.append("stage7 tag not set")
        print("FAIL stage7 tag")
    expect_guide("GUIDE_SEAGOD_T7", ("第7考 拔出海神三叉戟", "中央祭坛", "0,-20,7"))
    send("execute in douluo:seagod_realm run tp v37bot 0.5 -20 5.5", 0.3)
    send("execute as v37bot at v37bot run function douluo:gameplay/seagod/trial7_pull", 0.8)
    check("SEAGOD_T7_SCORE8", "score v37bot dl_seagod matches 8")
    has_adv("ADV_SEAGOD_TRIAL7", "douluo:gameplay/seagod/trial_7")
    if not wait_cond("entity @a[name=v37bot,tag=dl_sg_t8]", 5.0, dim="douluo:seagod_realm"):
        failures.append("stage8 tag not set")
        print("FAIL stage8 tag")
    else:
        print("OK   stage8 tag")

    # 第八考前置引导：修炼至 90 → 九环 → 魂骨 → 水池挑战
    send("scoreboard players set v37bot dl_rings 8", 0.12)
    send("scoreboard players set v37bot dl_power 85", 0.12)
    send("scoreboard players set v37bot dl_bone 0", 0.12)
    expect_guide("GUIDE_SEAGOD_T8_NEED_LV90", ("第8考", "先按 C 修炼至 90 级", "85 / 90", "无坐标目标"))
    send("scoreboard players set v37bot dl_power 90", 0.12)
    expect_guide("GUIDE_SEAGOD_T8_NEED_RINGS", ("第8考", "吸收魂环至九环", "-1252,66,-232", "8 / 9 环"))
    send("scoreboard players set v37bot dl_rings 9", 0.12)
    expect_guide("GUIDE_SEAGOD_T8_NEED_BONE", ("第8考", "收集 5 枚魂骨碎片", "魂骨 0 / 1", "无坐标目标"))
    send("scoreboard players set v37bot dl_bone 1", 0.12)
    expect_guide("GUIDE_SEAGOD_T8_READY", ("第8考", "第八考水池", "0,-19,36", "深海魔鲸王"))

    if wait_cond("entity @e[type=!minecraft:player,tag=dl_sg_t8_boss]", 6.0, dim="douluo:seagod_realm"):
        print("OK   t8 boss spawned")
    else:
        failures.append("t8 boss not spawned")
        print("FAIL t8 boss not spawned")
    send("execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t8_boss]", 0.35)
    wait_score("dl_seagod", 9, 6.0)
    has_adv("ADV_SEAGOD_TRIAL8", "douluo:gameplay/seagod/trial_8")

    # 第九考
    if wait_cond("entity @a[name=v37bot,tag=dl_sg_t9]", 6.0, dim="douluo:seagod_realm"):
        print("OK   stage9 tag")
    else:
        failures.append("stage9 tag not set")
        print("FAIL stage9 tag")
    expect_guide("GUIDE_SEAGOD_T9_PROGRESS0", ("第9考 七情考验", "七情祭坛", "七情进度 0 / 7", "0,-20,7"))
    send("scoreboard players set v37bot dl_seagod_p 3", 0.15)
    expect_guide("GUIDE_SEAGOD_T9_PROGRESS3", ("第9考 七情考验", "七情进度 3 / 7"))
    send("scoreboard players set v37bot dl_seagod_p 3", 0.1)
    for i in range(7):
        send("execute as v37bot at v37bot run function douluo:gameplay/seagod/trial9_next", 0.35)
        if score("dl_seagod") == 10:
            break
    wait_score("dl_seagod", 10, 4.0)
    has_adv("ADV_SEAGOD_TRIAL9", "douluo:gameplay/seagod/trial_9")
    check("SEAGOD_GOD_SCORE1", "score v37bot dl_god matches 1")

    # ---- 7) 海神圆满后的终局引导优先级 ----
    send("execute in minecraft:overworld run tp v37bot 0 101 0", 0.35)
    send("tag v37bot remove dl_hundred", 0.08)
    send("tag v37bot remove dl_killing_domain", 0.08)
    send("tag v37bot remove dl_killing_domain_awakened", 0.08)
    send("scoreboard players set v37bot dl_seagod 10", 0.12)
    send("scoreboard players set v37bot dl_story 15", 0.12)
    send("scoreboard players set v37bot dl_shalu_kills 0", 0.12)
    expect_guide("GUIDE_ENDGAME_NEED_SHALU", ("支线 · 杀戮之都百胜", "血玛丽酒馆", "1138,88,-3007", "0 / 100"))
    send("tag v37bot add dl_killing_domain", 0.08)
    expect_guide("GUIDE_ENDGAME_NEED_AWAKEN", ("支线 · 杀神领域觉醒", "杀神祭坛", "0,18,-1250"))
    send("tag v37bot add dl_killing_domain_awakened", 0.08)
    expect_guide("GUIDE_ENDGAME_FREE", ("旅程 · 自由探索", "全部主线目标已完成", "无坐标目标"))

    # ---- 8) 再次扫描执行错误 ----
    err_pat = re.compile(r"(Unknown command|Incorrect argument|Expected .* but|Failed to execute|No such entity|"
                         r"Invalid UUID|Could not execute|Unknown function|Parsing error|Failed to load function|"
                         r"Unknown or incomplete command)")
    err_lines = [l for l in lines if err_pat.search(l)]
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

    send("tag v37bot remove dl_probe_v37", 0.1)
    send("player v37bot kill", 0.3)
    send("stop", 1.0)
    try:
        p.wait(timeout=25)
    except Exception:
        p.kill()
    f.close()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())