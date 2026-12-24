# -*- coding: utf-8 -*-
"""V1.3.0 增量（金币栏 / 商城 / 魂导器）服务端探针。
覆盖：
1) 数据包加载无解析错误；dl_gold / dl_tool 目标存在
2) 数据包金魂币奖励改走金币栏（ftb_enter +20）；旧金魂币物品自动入账并删除
3) 酒馆 tavern_buy 改从金币栏扣款（余额充足成功 / 不足失败）
4) /douluobuy：材料商城、魂导器阁、旧城商队（含多件装）扣款发货、余额不足拒绝、扣款精确
5) /douluotool：五档容量 20/40/60/80/100；安装/存入/半组存入/取出/全部取出/卸下；重启后持久化
6) 商人 NPC：常驻生成（marker/model/text_display）；story scan 144/145；对话与帮助函数无命令错误
7) 日志运行时错误扫描
"""
import re
import subprocess
import threading
import time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG1 = SRV / "probe_v1302_run1.log"
LOG2 = SRV / "probe_v1302_run2.log"
failures = []


class Server:
    def __init__(self, log_path):
        self.lines = []
        self.log_path = log_path
        self.p = None
        self.f = None

    def start(self):
        self.p = subprocess.Popen([JAVA, "-Ddouluo.v1302.debug=true", "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"],
                                  cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding="utf-8", errors="replace", bufsize=1)
        self.f = open(self.log_path, "w", encoding="utf-8")

        def reader():
            for line in self.p.stdout:
                self.lines.append(line.rstrip("\n"))
                self.f.write(line)
                self.f.flush()
        threading.Thread(target=reader, daemon=True).start()
        t0 = time.time()
        while time.time() - t0 < 240 and not any("Done (" in l for l in self.lines):
            time.sleep(0.5)
        ok = any("Done (" in l for l in self.lines)
        print("server started:", ok, "in", round(time.time() - t0, 1), "s")
        if not ok:
            print("\n".join(self.lines[-40:]))
        time.sleep(2.2)
        return ok

    def send(self, cmd, wait=0.4):
        idx = len(self.lines)
        try:
            self.p.stdin.write(cmd + "\n")
            self.p.stdin.flush()
        except Exception as e:
            failures.append("send fail %s: %s" % (cmd, e))
            return []
        time.sleep(wait)
        return self.lines[idx:]

    def stop(self):
        try:
            self.send("stop", 0.8)
            self.p.wait(timeout=25)
        except Exception:
            try:
                self.p.kill()
            except Exception:
                pass
        try:
            self.f.close()
        except Exception:
            pass


def tag_ok(tag):
    print("OK  ", tag)


def tag_fail(tag, detail=""):
    print("FAIL", tag, "|", detail)
    failures.append(tag + " | " + str(detail)[:200])


def expect(tag, cond, detail=""):
    if cond:
        tag_ok(tag)
    else:
        tag_fail(tag, detail)
    return cond


def main():
    s = Server(LOG1)
    if not s.start():
        return 2

    def send(cmd, wait=0.4):
        return s.send(cmd, wait)

    def wait_say(text, timeout=4.0):
        end = time.time() + timeout
        while time.time() < end:
            if any(text in l for l in s.lines):
                return True
            time.sleep(0.12)
        return False

    def cond_ok(cond, wait=0.4):
        seq_t = "CHK_%d" % int(time.time() * 1000 % 1000000)
        send("execute " + ("unless " if cond.startswith("unless ") else "if ") + cond.replace("unless ", "", 1) + " run say " + seq_t, wait)
        end = time.time() + 3.0
        while time.time() < end:
            if any(seq_t in l and "<--[HERE]" not in l for l in s.lines):
                return True
            time.sleep(0.1)
        return False

    def expect_cond(tag, cond):
        ok = cond_ok(cond)
        if ok:
            tag_ok(tag)
        else:
            tag_fail(tag, cond)
        return ok

    def score(obj, who="v37bot", wait=0.28):
        for _ in range(5):
            out = send("scoreboard players get %s %s" % (who, obj), wait)
            m = re.search(r"has (-?\d+)", "\n".join(out))
            if m:
                return int(m.group(1))
            time.sleep(0.2)
        return None

    def read_fake(who):
        for _ in range(6):
            out = send("scoreboard players get %s v39probe" % who, 0.3)
            m = re.search(r"has (-?\d+)", "\n".join(out))
            if m:
                return int(m.group(1))
            time.sleep(0.25)
        return None

    def count_item(cmd):
        key = "p%d" % int(time.time() * 1000 % 100000)
        send("execute store result score %s v39probe run clear v37bot minecraft:snowball{CustomModelData:%d} 0" % (key, cmd), 0.3)
        v = read_fake(key)
        return 0 if v is None else v

    def count_vanilla(item):
        key = "p%d" % int(time.time() * 1000 % 100000)
        send("execute store result score %s v39probe run clear v37bot %s 0" % (key, item), 0.3)
        v = read_fake(key)
        return 0 if v is None else v

    def info_line():
        out = send("douluotool info v37bot", 0.4)
        for l in out:
            if "tier=" in l:
                return l.strip()
        # 再取一次（有时反馈在下一批）
        time.sleep(0.25)
        out = send("douluotool info v37bot", 0.4)
        for l in out:
            if "tier=" in l:
                return l.strip()
        return "\n".join(out)

    # ---------------- 1. 加载错误 ----------------
    bad_keys = ("Couldn't load", "Failed to load function", "Unknown function", "Parsing error",
                "Could not parse", "Invalid argument", "Failed to load", "Error executing function",
                "Unknown scoreboard objective", "Unknown command")
    bad = [l for l in s.lines if any(k in l for k in bad_keys) and ("douluo" in l or "function" in l.lower() or "Parsing" in l or "loot" in l.lower())]
    expect("LOAD_NO_ERRORS", not bad, "\n".join(bad[:8]))

    # ---------------- 2. 假玩家 ----------------
    send("forceload add -16 -16 16 16", 0.3)
    send("forceload add -1840 520 -1800 560", 0.3)
    send("fill -16 100 -16 16 100 16 minecraft:stone", 0.25)
    send("setworldspawn 0 101 0", 0.2)
    send("player v37bot spawn", 1.5)
    t0 = time.time()
    while time.time() - t0 < 15 and not any("v37bot joined the game" in l for l in s.lines):
        time.sleep(0.3)
    time.sleep(1.5)
    send("scoreboard players set v37bot dl_joined 1", 0.3)
    send("gamemode creative v37bot", 0.3)
    send("execute in minecraft:overworld run tp v37bot 0.5 101 0.5", 0.4)
    send("scoreboard objectives add v39probe dummy", 0.25)
    send("kill @e[type=minecraft:item]", 0.2)
    send("clear v37bot", 0.3)
    expect_cond("BOT_ALIVE", "entity @a[name=v37bot]")
    send("scoreboard players add v37bot dl_gold 0", 0.2)
    send("scoreboard players add v37bot dl_tool 0", 0.2)
    expect("OBJECTIVE_DL_GOLD", score("dl_gold") == 0, "dl_gold missing")
    expect("OBJECTIVE_DL_TOOL", score("dl_tool") == 0, "dl_tool missing")

    # ---------------- 3. 数据包奖励 → 金币栏 ----------------
    send("clear v37bot", 0.3)
    send("scoreboard players set v37bot dl_gold 0", 0.2)
    send("execute as v37bot run function douluo:gameplay/tangmen/ftb_enter", 0.5)
    g = score("dl_gold")
    expect("DP_REWARD_FTB_ENTER_20", g == 20, "dl_gold=%s" % g)
    expect("DP_REWARD_NO_GOLD_ITEM", count_item(2201) == 0, "legacy gold item still present")

    # ---------------- 4. 旧金魂币物品自动入账 ----------------
    send("clear v37bot", 0.3)
    send("kill @e[type=minecraft:item]", 0.2)
    send("scoreboard players set v37bot dl_gold 100", 0.2)
    send('give v37bot minecraft:snowball{CustomModelData:2201,display:{Name:\'{"text":"金魂币"}\'}} 7', 0.3)
    time.sleep(1.6)
    g = score("dl_gold")
    c = count_item(2201)
    expect("LEGACY_GOLD_AUTO_DEPOSIT", g == 107, "dl_gold=%s (expect 107)" % g)
    expect("LEGACY_GOLD_ITEM_REMOVED", c == 0, "legacy item count=%s" % c)

    # ---------------- 5. 酒馆 tavern_buy 金币栏扣款 ----------------
    send("scoreboard players set v37bot dl_gold 5", 0.2)
    send("clear v37bot", 0.3)
    send("execute as v37bot run function douluo:gameplay/storyline/tavern_buy", 0.6)
    g = score("dl_gold"); pot = count_vanilla("minecraft:potion")
    expect("TAVERN_BUY_DEDUCT", g == 4, "dl_gold=%s" % g)
    expect("TAVERN_BUY_GIVES_POTION", pot == 1, "potion=%s" % pot)
    send("scoreboard players set v37bot dl_gold 0", 0.2)
    send("clear v37bot", 0.3)
    send("execute as v37bot run function douluo:gameplay/storyline/tavern_buy", 0.6)
    g = score("dl_gold"); pot = count_vanilla("minecraft:potion")
    expect("TAVERN_BUY_NO_GOLD_REJECT", g == 0 and pot == 0, "dl_gold=%s potion=%s" % (g, pot))
    # 原生金币物品已不存在时仍能购买（不再依赖 2201 物品）
    expect("TAVERN_BUY_NO_GOLD_ITEM_USED", count_item(2201) == 0)

    # ---------------- 6. /douluobuy 商城购买 ----------------
    send("clear v37bot", 0.3)
    send("kill @e[type=minecraft:item]", 0.2)
    send("douluogold set v37bot 100", 0.3)
    send("douluobuy v37bot 1 3", 0.4)  # 木棍 id1 2金 -> 6
    g = score("dl_gold"); sticks = count_vanilla("minecraft:stick")
    expect("SHOP_BUY_MATS_DEDUCT", g == 94, "dl_gold=%s" % g)
    expect("SHOP_BUY_MATS_DELIVER", sticks == 3, "stick=%s" % sticks)
    # 余额不足
    send("clear v37bot", 0.3)
    send("douluogold set v37bot 5", 0.25)
    send("douluobuy v37bot 1 3", 0.4)
    g = score("dl_gold"); sticks = count_vanilla("minecraft:stick")
    expect("SHOP_BUY_INSUFFICIENT_REJECT", g == 5 and (sticks or 0) == 0, "dl_gold=%s stick=%s" % (g, sticks))
    # 魂导器阁 tier1（id22，1000）与 tier5（id26，5000）
    send("clear v37bot", 0.3)
    send("douluogold set v37bot 5000", 0.25)
    send("douluobuy v37bot 22 1", 0.4)
    g = score("dl_gold"); t1 = count_item(2450)
    expect("SHOP_BUY_TOOL_TIER1", g == 4000 and t1 == 1, "dl_gold=%s tier1=%s" % (g, t1))
    send("clear v37bot", 0.3)
    send("douluogold set v37bot 6000", 0.25)
    send("douluobuy v37bot 26 1", 0.4)
    g = score("dl_gold"); t5 = count_item(2454)
    expect("SHOP_BUY_TOOL_TIER5", g == 1000 and t5 == 1, "dl_gold=%s tier5=%s" % (g, t5))
    # 旧城商队：id27 武魂觉醒石 5 金；id30 疗伤药 2 金/份=2件；id32 箭匣 4 金/份=8件
    send("clear v37bot", 0.3)
    send("douluogold set v37bot 1000", 0.25)
    send("douluobuy v37bot 27 2", 0.4)
    g = score("dl_gold"); c2210 = count_item(2210)
    expect("SHOP_BUY_LEGACY_CMD", g == 990 and c2210 == 2, "dl_gold=%s 2210=%s" % (g, c2210))
    send("douluobuy v37bot 30 1", 0.4)  # 疗伤药 2金/份(2件)
    g = score("dl_gold"); c2215 = count_item(2215)
    expect("SHOP_BUY_LEGACY_BUNDLE", g == 988 and c2215 == 2, "dl_gold=%s 2215=%s" % (g, c2215))
    send("douluobuy v37bot 32 1", 0.4)  # 诸葛神弩箭匣 4金/份(8件)
    g = score("dl_gold"); c2219 = count_item(2219)
    expect("SHOP_BUY_LEGACY_BUNDLE8", g == 984 and c2219 == 8, "dl_gold=%s 2219=%s" % (g, c2219))
    # 不存在的商品（id 999）应拒绝且不扣款
    send("douluobuy v37bot 999 1", 0.4)
    g = score("dl_gold")
    expect("SHOP_BUY_BAD_GOODS_REJECT", g == 984, "dl_gold=%s" % g)

    # ---------------- 7. 魂导器：槽位 / 存储 / 容量 / 持久化 ----------------
    send("clear v37bot", 0.3)
    send("kill @e[type=minecraft:item]", 0.2)
    send("douluotool install v37bot 1", 0.55)
    inf = info_line()
    expect("TOOL_INSTALL_TIER1_CAP20", "tier=1" in inf and "cap=20" in inf, inf)
    expect("TOOL_SCORE_TIER1", score("dl_tool") == 1, "dl_tool=%s" % score("dl_tool"))

    # 存入整组
    send("give v37bot minecraft:diamond 5", 0.45)
    send("douluotool deposit v37bot 0", 0.5)
    inf = info_line()
    diamonds_inv = count_vanilla("minecraft:diamond")
    expect("TOOL_DEPOSIT_SLOT0", "used=1" in inf and "items=5" in inf, inf)
    expect("TOOL_DEPOSIT_LEAVES_INV", diamonds_inv == 0, "diamond in inv=%s" % diamonds_inv)
    # 取出
    send("douluotool withdraw v37bot 0", 0.5)
    inf = info_line(); diamonds_inv = count_vanilla("minecraft:diamond")
    expect("TOOL_WITHDRAW_SLOT0", "used=0" in inf and "items=0" in inf and diamonds_inv == 5, inf + " inv=%s" % diamonds_inv)
    # 半组存入（7 颗取上整 4 颗入囊，背包余 3）+ 全部取回
    send("clear v37bot", 0.3)
    send("give v37bot minecraft:diamond 7", 0.45)
    send("douluotool deposit v37bot 0 half", 0.5)
    inf = info_line(); diamonds_inv = count_vanilla("minecraft:diamond")
    expect("TOOL_DEPOSIT_HALF", "used=1" in inf and "items=4" in inf and diamonds_inv == 3, inf + " inv=%s" % diamonds_inv)
    send("douluotool takeall v37bot", 0.5)
    inf = info_line(); diamonds_inv = count_vanilla("minecraft:diamond")
    expect("TOOL_TAKEALL", "used=0" in inf and "items=0" in inf and diamonds_inv == 7, inf + " inv=%s" % diamonds_inv)

    # 五档容量逐一验证
    exp_caps = {1: 20, 2: 40, 3: 60, 4: 80, 5: 100}
    for tier, cap in exp_caps.items():
        send("douluotool install v37bot %d" % tier, 0.45)
        inf = info_line()
        expect("TOOL_TIER%d_CAP%d" % (tier, cap), ("tier=%d" % tier) in inf and ("cap=%d" % cap) in inf, inf)
    # 当前 tier5：存 3 颗钻石用于持久化验证
    send("clear v37bot", 0.3)
    send("give v37bot minecraft:diamond 3", 0.45)
    send("douluotool deposit v37bot 0", 0.5)
    inf = info_line()
    expect("TOOL_TIER5_DEPOSIT", "tier=5" in inf and "cap=100" in inf and "items=3" in inf, inf)

    # ---------------- 8. 商人 NPC 与 story 触发 ----------------
    send("execute in minecraft:overworld run tp v37bot -1822.5 66.0 542.5", 0.8)
    time.sleep(2.2)
    expect_cond("NPC_MAT_MARKER", "entity @e[type=minecraft:marker,tag=dl_story_mat_merchant,tag=dl_v1302]")
    expect_cond("NPC_MAT_MODEL", "entity @e[type=minecraft:item_display,tag=dl_story_model_mat_merchant,tag=dl_v1302]")
    expect_cond("NPC_MAT_NAME", "entity @e[type=minecraft:text_display,tag=dl_story_name_mat_merchant,tag=dl_v1302]")
    expect_cond("NPC_TOOL_MARKER", "entity @e[type=minecraft:marker,tag=dl_story_tool_merchant,tag=dl_v1302]")
    expect_cond("NPC_TOOL_MODEL", "entity @e[type=minecraft:item_display,tag=dl_story_model_tool_merchant,tag=dl_v1302]")
    expect_cond("NPC_TOOL_NAME", "entity @e[type=minecraft:text_display,tag=dl_story_name_tool_merchant,tag=dl_v1302]")
    # 重复调用 ensure 不应产生重复实体
    send("function douluo:gameplay/shop/ensure_merchants", 0.5)
    send("function douluo:gameplay/shop/ensure_merchants", 0.5)
    send("execute if entity @e[type=minecraft:marker,tag=dl_story_mat_merchant] run say MAT_DUP_CHECK", 0.3) if False else None
    out = send("execute store result score mcnt v39probe if entity @e[type=minecraft:marker,tag=dl_story_mat_merchant]", 0.35)
    cnt = read_fake("mcnt")
    expect("NPC_MAT_SINGLE_INSTANCE", cnt == 1, "markers=%s" % cnt)
    out = send("execute store result score tcnt v39probe if entity @e[type=minecraft:marker,tag=dl_story_tool_merchant]", 0.35)
    cnt = read_fake("tcnt")
    expect("NPC_TOOL_SINGLE_INSTANCE", cnt == 1, "markers=%s" % cnt)
    # 扫描：靠近材料商人 -> 144
    send("execute in minecraft:overworld run tp v37bot -1825.5 66.0 540.5", 0.5)
    t0 = time.time(); near = None
    while time.time() - t0 < 5:
        near = score("dl_story_near", wait=0.3)
        if near == 144:
            break
        time.sleep(0.35)
    expect("SCAN_MAT_MERCHANT_144", near == 144, "dl_story_near=%s" % near)
    # 靠近魂导器商人 -> 145
    send("execute in minecraft:overworld run tp v37bot -1817.5 66.0 544.5", 0.5)
    t0 = time.time(); near = None
    while time.time() - t0 < 5:
        near = score("dl_story_near", wait=0.3)
        if near == 145:
            break
        time.sleep(0.35)
    expect("SCAN_TOOL_MERCHANT_145", near == 145, "dl_story_near=%s" % near)
    # 触发对话与函数（无命令错误即可；输出 tellraw 只发给玩家）
    send("execute in minecraft:overworld run tp v37bot -1825.5 66.0 540.5", 0.4)
    send("execute as v37bot run trigger dl_trigger set 144", 0.55)
    send("execute as v37bot run trigger dl_trigger set 145", 0.55)
    send("execute as v37bot run function douluo:gameplay/shop/talk_mat_merchant", 0.4)
    send("execute as v37bot run function douluo:gameplay/shop/talk_tool_merchant", 0.4)
    send("execute as v37bot run function douluo:gameplay/help_cheats/shop", 0.5)
    send("execute as v37bot run function douluo:gameplay/help", 0.5)
    send("execute as v37bot run function douluo:gameplay/help_cheats", 0.5)
    send("execute as v37bot run function douluo:gameplay/shop/give_tool_5", 0.5)
    expect("HELP_GIVE_TOOL5", count_item(2454) >= 1, "cmd2454=%s" % count_item(2454))
    send("clear v37bot", 0.3)

    # 完整日志错误扫描（第一次启动）
    runtime_bad = [l for l in s.lines if any(k in l for k in ("Error executing function", "Unknown function", "Parsing error",
                                                                 "Couldn't load", "Failed to load function", "Unknown scoreboard objective"))]
    runtime_bad += [l for l in s.lines if ("douluo-ui" in l.lower() or "douluo" in l.lower() or "SoulTool" in l or "ShopManager" in l or "CurrencyManager" in l)
                    and ("Exception" in l or "ERROR" in l or "crash" in l.lower())]
    # 过滤探针自身故意发的 ssave 未知命令（不属于数据包/模组）
    runtime_bad = [l for l in runtime_bad if "ssave" not in l]
    expect("RUNTIME_NO_COMMAND_OR_MOD_ERRORS", not runtime_bad, "\n".join(runtime_bad[:8]))

    s.stop()
    time.sleep(1.5)

    # ---------------- 9. 重启后持久化 ----------------
    s2 = Server(LOG2)
    if not s2.start():
        return 2
    s = s2

    def send(cmd, wait=0.4):
        return s2.send(cmd, wait)

    def score2(obj, who="v37bot", wait=0.28):
        for _ in range(5):
            out = send("scoreboard players get %s %s" % (who, obj), wait)
            m = re.search(r"has (-?\d+)", "\n".join(out))
            if m:
                return int(m.group(1))
            time.sleep(0.2)
        return None

    def count_item2(cmd):
        key = "q%d" % int(time.time() * 1000 % 100000)
        send("execute store result score %s v39probe run clear v37bot minecraft:snowball{CustomModelData:%d} 0" % (key, cmd), 0.3)
        for _ in range(6):
            out = send("scoreboard players get %s v39probe" % key, 0.3)
            m = re.search(r"has (-?\d+)", "\n".join(out))
            if m:
                return int(m.group(1))
            time.sleep(0.25)
        return 0

    def info2():
        out = send("douluotool info v37bot", 0.45)
        for l in out:
            if "tier=" in l:
                return l.strip()
        time.sleep(0.25)
        out = send("douluotool info v37bot", 0.45)
        for l in out:
            if "tier=" in l:
                return l.strip()
        return "\n".join(out)

    send("player v37bot spawn", 1.5)
    t0 = time.time()
    while time.time() - t0 < 15 and not any("v37bot joined the game" in l for l in s.lines):
        time.sleep(0.3)
    time.sleep(1.8)
    send("scoreboard players set v37bot dl_joined 1", 0.3)
    send("gamemode creative v37bot", 0.3)
    send("execute in minecraft:overworld run tp v37bot 0.5 101 0.5", 0.4)
    send("scoreboard objectives add v39probe dummy", 0.25)
    send("kill @e[type=minecraft:item]", 0.2)
    send("clear v37bot", 0.3)
    inf = info2()
    expect("TOOL_PERSIST_AFTER_RESTART", "tier=5" in inf and "cap=100" in inf and "used=1" in inf and "items=3" in inf, inf)
    expect("TOOL_SCORE_PERSIST", score2("dl_tool") == 5, "dl_tool=%s" % score2("dl_tool"))
    # 持久化后取出 3 钻石
    send("douluotool withdraw v37bot 0", 0.5)
    send("execute store result score dia2 v39probe run clear v37bot minecraft:diamond 0", 0.35)
    cnt = None
    for _ in range(6):
        o = send("scoreboard players get dia2 v39probe", 0.3)
        m = re.search(r"has (-?\d+)", "\n".join(o))
        if m:
            cnt = int(m.group(1)); break
        time.sleep(0.25)
    expect("TOOL_PERSIST_WITHDRAW_DIAMOND3", cnt == 3, "diamond=%s" % cnt)
    # 卸下：回收魂导器物品（CMD 2454）+ 清空槽位
    send("clear v37bot", 0.3)
    send("douluotool uninstall v37bot", 0.55)
    inf = info2()
    t5item = count_item2(2454)
    expect("TOOL_UNINSTALL_CLEARS", "tier=0" in inf and score2("dl_tool") == 0, inf + " dl_tool=%s" % score2("dl_tool"))
    expect("TOOL_UNINSTALL_RETURNS_ITEM", t5item == 1, "cmd2454=%s" % t5item)

    # 第二次启动日志错误
    bad2 = [l for l in s.lines if any(k in l for k in ("Error executing function", "Unknown function", "Parsing error",
                                                             "Couldn't load", "Failed to load function", "Unknown scoreboard objective"))]
    bad2 += [l for l in s.lines if ("ShopManager" in l or "SoulTool" in l or "CurrencyManager" in l) and ("Exception" in l or "ERROR" in l)]
    expect("RUNTIME2_NO_ERRORS", not bad2, "\n".join(bad2[:8]))
    s.stop()

    print("=" * 60)
    print("FAILURES:", len(failures))
    for x in failures:
        print(" -", x)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())