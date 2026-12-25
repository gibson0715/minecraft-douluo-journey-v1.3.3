# -*- coding: utf-8 -*-
"""V1.3.5 探针：全新视觉小说对话系统（协议 v2 / 会话与一次性选项 / 对话无敌 / 对话内商城返回 /
Boss 战后自动后日谈与战败重试 / 新玩家无 NPC 开场独白 / 数据包多页多说话人 / 性能与稳定性）。"""
import re
import subprocess
import threading
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
WP = ROOT / "work_gameplay"
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
JAR = WP / ".." / "work_uimod" / "build" / "libs" / "douluo-ui-1.18.0.jar"
DP = WP / "git_repo_v133/datapack/douluo_gameplay"
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:300]) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


mod_main = WP / "git_repo_v133/mod/src/main/java/com/douluo/ui"
mod_client = WP / "git_repo_v133/mod/src/client/java/com/douluo/ui/client"
db_src = (mod_main / "DialogBridge.java").read_text(encoding="utf-8")
ep_src = (mod_main / "BossEpilogues.java").read_text(encoding="utf-8")
ds_src = (mod_client / "DialogScreen.java").read_text(encoding="utf-8")
cli_src = (mod_client / "DouluoUiClient.java").read_text(encoding="utf-8")
shop_src = (mod_client / "ShopScreen.java").read_text(encoding="utf-8")
msrc = (mod_main / "DouluoUiMod.java").read_text(encoding="utf-8")

# ---------------- 静态检查：协议与客户端规范 ----------------
check("src_protocol_magic", "DIALOG_PROTOCOL_MAGIC = 0x444C4F47" in db_src)
check("src_multi_page_headers", "=====" in ds_src and "isHeader" in ds_src and "Block(" in ds_src)
check("src_typewriter_45cps", "CHARS_PER_SECOND = 45f" in ds_src)
check("src_option_delays_005_008", "OPTION_START_DELAY_MS = 50" in ds_src and "OPTION_STAGGER_MS = 80" in ds_src)
check("src_option_width_200_300", "MathHelper.clamp(Math.round(this.width * 0.29f), 200, 300)" in ds_src)
check("src_world_not_paused", "public boolean shouldPause() {\n        return false;\n    }" in ds_src and "super.render(" not in ds_src)
check("src_black_bars_8pct", "this.height * 0.08f" in ds_src)
check("src_portrait_preserved", "PortraitLibrary.resolve(" in ds_src)
check("src_keys_hist_auto_fast", '"H"' in ds_src or "GLFW_KEY_H" in ds_src)
check("src_history_auto_fast_keys", "GLFW_KEY_H" in ds_src and "GLFW_KEY_A" in ds_src and "GLFW_KEY_F" in ds_src)
check("src_server_choice_once", "s.used[optionIndex]" in db_src and "CHOICE_DEBOUNCE_TICKS" in db_src)
check("src_server_modal_and_reopen", "noteModalOpen" in db_src and "reopenDialog" in db_src and "modalClose" in db_src)
check("src_shop_calls_modal", "DialogBridge.noteModalOpen(player)" in (mod_main / "ShopManager.java").read_text(encoding="utf-8"))
check("src_shop_screen_returns_dialog", "consumeShopReturnSnapshot()" in shop_src and "new DialogScreen(" in shop_src)
check("src_client_snapshot", "lastDialogSnapshot" in cli_src and "sendDialogReopen" in cli_src)
check("src_intro_monologue", "sendIntroMonologue" in db_src and "INTRO_DELAY_TICKS" in db_src)
check("src_defeat_retry", "sendDefeatDialog" in db_src and "onPlayerRespawn" in db_src)
check("src_victory_epilogue", "sendVictoryDialog" in db_src and "DL_POST_WIN" in db_src)
check("src_boss_epilogues_13", len(re.findall(r"^\s*add\(\d+,", ep_src, re.M)) == 13, len(re.findall(r"^\s*add\(\d+,", ep_src, re.M)))

# ---------------- 静态检查：数据包 ----------------
meta = (DP / "pack.mcmeta").read_text(encoding="utf-8")
check("pack_v135", "v135" in meta and "V1.3.5" in meta)
boss_dir = DP / "data/douluo/functions/gameplay/boss"
keys = ["titan_ape", "azure_bull_python", "ice_scorpion", "deep_sea_whale", "hu_lie_na", "xie_yue", "yan",
        "gu_rong", "tang_hao", "bo_sai_xi", "tang_chen", "tang_san", "bi_dong"]
miss_marker = [k for k in keys if ("[[DL_POST_WIN:%s]]" % k) not in (boss_dir / f"reward_{k}.mcfunction").read_text(encoding="utf-8")]
check("dp_reward_markers_13", not miss_marker, miss_marker)
for k in keys:
    txt = (boss_dir / f"reward_{k}.mcfunction").read_text(encoding="utf-8")
    if "tellraw @a[distance=..80]" not in txt.split("DL_POST_WIN")[0].splitlines()[-1]:
        check(f"dp_marker_selector_{k}", False, txt.splitlines()[-1])
god_ok = True
for fn, title in [("talk_tang_chen", "唐晨 · 修罗神位传承"), ("talk_bi_dong", "比比东 · 罗刹神位传承"),
                  ("talk_qian_renxue", "千仞雪 · 天使神位传承"), ("talk_oscar", "奥斯卡 · 食神位传承"),
                  ("talk_ning_rongrong", "宁荣荣 · 九彩神女位传承")]:
    txt = (DP / f"data/douluo/functions/gameplay/story/{fn}.mcfunction").read_text(encoding="utf-8")
    if f"===== {title} =====" not in txt or "──" in txt:
        god_ok = False
        check(f"dp_god_header_{fn}", False, title)
check("dp_god_headers_5", god_ok)
st = (DP / "data/douluo/functions/gameplay/storyline/start.mcfunction").read_text(encoding="utf-8")
sa = (DP / "data/douluo/functions/gameplay/storyline/start_apply.mcfunction").read_text(encoding="utf-8")
check("dp_start_multi_speaker", "===== 老杰克 · 圣魂村村长 =====" in st and "===== 旁白 · 第一章·血信 =====" in sa)
check("dp_ensure_count_53", len(list((DP / "data/douluo/functions/gameplay").rglob("ensure_*.mcfunction"))) == 53)
ensure_files = sorted((DP / "data/douluo/functions/gameplay").rglob("ensure_*.mcfunction"))
selpat = re.compile(r"@e\[[^\]]*\]")
unscoped = []
missing_pos = []
for f in ensure_files:
    for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        for m in selpat.finditer(s):
            sel = m.group(0)
            if not any(t in sel for t in ("distance=", "dx=", "x=", "r=", "rm=")):
                unscoped.append((f.name, i, s[:100]))
        if "@e[" in s and "distance=" in s and "positioned " not in s and "at @s" not in s:
            missing_pos.append((f.name, i, s[:100]))
check("dp_ensure_no_unscoped_selectors", not unscoped, unscoped[:2])
check("dp_ensure_scoped_with_positioned", not missing_pos, missing_pos[:2])

# ---------------- 静态检查：jar ----------------
z = zipfile.ZipFile(JAR)
names = set(z.namelist())
for cls in ["com/douluo/ui/DialogBridge.class", "com/douluo/ui/BossEpilogues.class",
            "com/douluo/ui/client/DialogScreen.class", "com/douluo/ui/client/ShopScreen.class"]:
    check("jar_has_" + cls.split("/")[-1], cls in names)
db_class = z.read("com/douluo/ui/DialogBridge.class")
check("jar_dialog_log_tag", b"[douluo-dialog]" in db_class and b"choice_reject" in db_class)
check("jar_has_perf_watchdog", "com/douluo/ui/client/PerfWatchdog.class" in names)
check("jar_has_questguide_cache", b"[douluo-perf]" in z.read("com/douluo/ui/client/PerfWatchdog.class"))

# ---------------- 动态（服务端无头探针） ----------------
lines = []
p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-Ddouluo.test.forceUiClient=true", "-jar",
                      str(SRV / "fabric-server-launch.jar"), "nogui"],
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
time.sleep(4.0)
boot_errs = [l for l in lines if re.search(r"Failed to load|Couldn't load function|Unknown or incomplete|Invalid.*function|Exception", l)]
check("no_boot_errors", not boot_errs, boot_errs[:3])


def send(cmd, wait=0.4):
    time.sleep(0.15)
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def all_text():
    return "\n".join(lines)


def info(player="mp1"):
    seg = send(f"douluo_dialog_test {player} info", 0.35)
    for l in reversed(seg):
        if "[dialog-test]" in l:
            return l
    for l in reversed(lines):
        if "[dialog-test]" in l:
            return l
    return ""


def kv(info_line, key):
    m = re.search(re.escape(key) + r"=([^\s]+)", info_line)
    return m.group(1) if m else None


def health():
    seg = send("data get entity mp1 Health", 0.35)
    for l in seg:
        m = re.search(r"has the following entity data: ([0-9.]+)f?", l)
        if m:
            return float(m.group(1))
    return None


send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_v135 dummy", 0.2)
send("scoreboard players set mp1 dl_awakened 0", 0.25)
send("player mp1 spawn", 1.8)
send("gamemode spectator mp1", 0.25)
send("tp mp1 1346.5 100 -1677.5", 0.25)
# 1) 新玩家无 NPC 开场独白：进服 5 秒后触发
n0 = len(lines)
time.sleep(6.5)
seg = lines[n0:]
check("intro_opened_5s", any("open UI player=mp1" in l and "options=1" in l for l in seg), [l for l in seg if "douluo-dialog" in l][-3:])
i1 = info()
check("intro_state_active_invincible", kv(i1, "invincible") == "true" and kv(i1, "active") not in (None, "0") and kv(i1, "options") == "1", i1)
send("douluo_dialog_test mp1 close", 0.3)
i2 = info()
check("close_clears_invincible", kv(i2, "invincible") == "false" and kv(i2, "active") == "0", i2)

# 2) 对话中无敌：对话期间伤害无效，关闭后恢复受伤
send("effect clear mp1", 0.25)
send("gamemode survival mp1", 0.25)
send("tp mp1 1346.5 72 -1677.5", 0.35)
send("effect give mp1 resistance 600 4 true", 0.2)
# 先清掉抗性再测伤害；只保留慢掉落防摔
send("effect clear mp1", 0.2)
send("effect give mp1 slow_falling 600 1 true", 0.2)
raw_dialog = ('tellraw mp1 [{"text":"===== 探针 · 无敌测试 =====","italic":false},'
              '{"text":"对话中不可被攻击。","italic":false},'
              '{"text":"[关闭测试对话]","italic":false,"clickEvent":{"action":"run_command","value":"/say PROBE_CLOSE_BTN"}}]')
n0 = len(lines)
send(raw_dialog, 0.6)
check("probe_dialog_opened", any("open UI player=mp1" in l and "options=1" in l for l in lines[n0:]), lines[n0:][-3:])
i3 = info()
check("probe_dialog_invincible", kv(i3, "invincible") == "true" and kv(i3, "active") not in (None, "0"), i3)
n0 = len(lines)
send("damage mp1 2 minecraft:generic", 0.4)
seg = lines[n0:]
check("damage_blocked_during_dialog", any("invulnerable to the given damage type" in l for l in seg) and not any("Applied 2.0 damage to mp1" in l for l in seg), seg[-3:])
send("douluo_dialog_test mp1 close", 0.3)
n0 = len(lines)
send("damage mp1 2 minecraft:generic", 0.4)
seg = lines[n0:]
check("damage_applies_after_dialog", any("Applied 2.0 damage to mp1" in l for l in seg), seg[-3:])

# 3) 会话选项校验：关闭→重开恢复 / 选项执行一次 / 宽限期自动收尾 / 一次性选项拒绝重复
raw2 = ('tellraw mp1 [{"text":"===== 探针 · 会话校验 =====","italic":false},'
        '{"text":"测试两个选项。","italic":false},'
        '{"text":"[执行一次 A]","italic":false,"clickEvent":{"action":"run_command","value":"/say PROBE_A_OK"}},'
        '{"text":"[关闭]","italic":false,"clickEvent":{"action":"run_command","value":"/say PROBE_B_OK"}}]')
n0 = len(lines)
send(raw2, 0.6)
m_open = None
for l in lines[n0:]:
    m = re.search(r"open UI player=mp1 .*session=(\d+) options=2", l)
    if m:
        m_open = int(m.group(1))
check("session_opened_options2", m_open is not None, [l for l in lines[n0:] if "douluo-dialog" in l][-3:])
sid = m_open or 0
i4 = info()
check("session_state_rev0", kv(i4, "active") == str(sid) and kv(i4, "options") == "2" and kv(i4, "rev") == "0", i4)
send("douluo_dialog_test mp1 close", 0.3)
i4b = info()
check("close_keeps_reopen_snapshot", kv(i4b, "invincible") == "false" and kv(i4b, "active") == "0" and kv(i4b, "closed") == str(sid), i4b)
send(f"douluo_dialog_test mp1 reopen {sid}", 0.35)
i6 = info()
check("reopen_restores", kv(i6, "invincible") == "true" and kv(i6, "active") == str(sid) and kv(i6, "used") == "00", i6)
n0 = len(lines)
send(f"douluo_dialog_test mp1 choice_session {sid} 0", 0.5)
seg = lines[n0:]
check("choice_executed", any(f"choice player=mp1 session={sid}" in l and "option=0" in l and "cmd=/say PROBE_A_OK" in l for l in seg), seg[-3:])
time.sleep(0.8)  # > 8 tick 宽限期，无后续对话应自动解除无敌并结束会话
i5 = info()
check("choice_grace_clears", kv(i5, "invincible") == "false" and kv(i5, "active") == "0", i5)

# 4) 对话内打开商城：模态保持无敌；返回原节点 / 直接关店收尾
n0 = len(lines)
send("execute as mp1 at @s run function douluo:gameplay/shop/talk_mat_merchant", 0.6)
m_shop = None
for l in lines[n0:]:
    m = re.search(r"open UI player=mp1 .*session=(\d+) options=1", l)
    if m:
        m_shop = int(m.group(1))
check("shop_dialog_opened", m_shop is not None, [l for l in lines[n0:] if "douluo-dialog" in l][-3:])
ssid = m_shop or 0
n0 = len(lines)
send(f"douluo_dialog_test mp1 choice_session {ssid} 0", 0.7)
check("shop_choice_executed", any(f"choice player=mp1 session={ssid}" in l and "cmd=/douluo_shop mats" in l for l in lines[n0:]), lines[n0:][-3:])
time.sleep(0.8)
i8 = info()
check("modal_keeps_invincible", kv(i8, "active") == str(ssid) and kv(i8, "modal") == "true" and kv(i8, "invincible") == "true", i8)
n0 = len(lines)
send(f"douluo_dialog_test mp1 choice_session {ssid} 0", 0.45)
seg = lines[n0:]
check("duplicate_choice_rejected", any("choice_reject" in l and "reason=duplicate_one_time" in l for l in seg), seg[-3:])
i8b = info()
check("reject_keeps_state", kv(i8b, "rev") == "1" and kv(i8b, "used") == "1" and kv(i8b, "active") == str(ssid), i8b)
send(f"douluo_dialog_test mp1 reopen {ssid}", 0.35)
i9 = info()
check("shop_return_resumes", kv(i9, "active") == str(ssid) and kv(i9, "modal") == "false" and kv(i9, "invincible") == "true", i9)
send("douluo_dialog_test mp1 close", 0.3)
# 第二次：打开商城后直接关店（不返回对话）
n0 = len(lines)
send("execute as mp1 at @s run function douluo:gameplay/shop/talk_tool_merchant", 0.6)
m_shop2 = None
for l in lines[n0:]:
    m = re.search(r"open UI player=mp1 .*session=(\d+) options=1", l)
    if m:
        m_shop2 = int(m.group(1))
ssid2 = m_shop2 or 0
check("tool_merchant_opened", m_shop2 is not None)
send(f"douluo_dialog_test mp1 choice_session {ssid2} 0", 0.6)
send("douluo_dialog_test mp1 modal_close", 0.35)
i10 = info()
check("modal_close_clears", kv(i10, "active") == "0" and kv(i10, "invincible") == "false", i10)

# 5) 多页多说话人：神位对话应拆为两页（挑战 Boss + 神位传承）
n0 = len(lines)
send("execute as mp1 at @s run function douluo:gameplay/story/talk_tang_chen", 0.7)
m_tc = None
for l in lines[n0:]:
    m = re.search(r"open UI player=mp1 lines=(\d+) session=(\d+) options=(\d+)", l)
    if m:
        m_tc = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
check("tangchen_multi_page_session", m_tc is not None and m_tc[0] >= 7 and m_tc[2] >= 1, m_tc)
send("douluo_dialog_test mp1 close", 0.25)

# 6) Boss 战胜标记：0.5 秒后自动弹出战后后日谈
n0 = len(lines)
send('tellraw mp1 {"text":"[[DL_POST_WIN:titan_ape]]","italic":false,"color":"dark_gray"}', 1.1)
seg = lines[n0:]
check("victory_scheduled", any("post_win_scheduled player=mp1 boss=titan_ape" in l for l in seg), [l for l in seg if "douluo-dialog" in l][-4:])
check("victory_dialog_opened", any("open UI player=mp1" in l and "options=1" in l for l in seg), [l for l in seg if "douluo-dialog" in l][-4:])
i11 = info()
check("victory_dialog_active", kv(i11, "active") not in (None, "0") and kv(i11, "invincible") == "true", i11)
send("douluo_dialog_test mp1 close", 0.25)

# 7) Boss 战场阵亡 → 复活 0.5 秒后失败重试窗口
# 注意：dl_in_arena 标签若在主世界单独添加，会被 extra_tick 立即移除；
# 必须像 arena_enter_*.mcfunction 一样在同一 tick 内“先加标签、再切维度传送”。
send("scoreboard players set #arena dl_arena_boss 1", 0.2)
time.sleep(0.15)
p.stdin.write("tag mp1 add dl_in_arena\nexecute as mp1 in douluo:boss_arena run tp @s 0.5 26 0.5\n")
p.stdin.flush()
time.sleep(0.4)
n0 = len(lines)
send("douluo_dialog_test mp1 fake_death", 0.3)
send("douluo_dialog_test mp1 fake_respawn", 1.1)
seg = lines[n0:]
check("arena_death_recorded", any("arena_death player=mp1 boss=1" in l for l in seg), [l for l in seg if "douluo-dialog" in l][-5:])
check("defeat_dialog_opened", any("open UI player=mp1" in l and "options=2" in l for l in seg), [l for l in seg if "douluo-dialog" in l][-5:])
i12 = info()
check("defeat_dialog_active", kv(i12, "active") not in (None, "0") and kv(i12, "options") == "2", i12)
send("douluo_dialog_test mp1 close", 0.25)
send("scoreboard players set #arena dl_arena_boss 0", 0.2)
send("tag mp1 remove dl_in_arena", 0.2)
send("execute as mp1 in minecraft:overworld run tp @s 1346.5 72 -1677.5", 0.4)

# 8) 回归：v50 性能修复仍生效（天斗城 ensure 巡检去重，楼高恰好 1 套）
def get_score(player, obj):
    seg = send(f"scoreboard players get {player} {obj}", 0.35)
    for l in seg:
        m = re.search(r"has (\-?\d+) \[", l)
        if m:
            return int(m.group(1))
    return None

send("tp mp1 1346.5 72 -1677.5", 0.4)
time.sleep(7.5)
send("scoreboard players set #c probe_v135 0", 0.2)
send("execute in minecraft:overworld positioned 1345 72 -1673 as @e[tag=dl_story_lou_gao,distance=..48] run scoreboard players add #c probe_v135 1", 0.3)
n_lg = get_score("#c", "probe_v135")
check("regression_npc_lougao_single", n_lg == 1, n_lg)

# 9) 运行期无异常 / 无数据包函数报错
errs = [l for l in lines if "[douluo-dialog] open UI" not in l and re.search(
    r"Unknown or incomplete|Invalid.*function|Failed to load|Couldn't load function|Encountered an unexpected exception|process_fail|choice_exec_fail", l)]
check("no_runtime_errors", not errs, errs[:4])

send("stop", 1.5)
try:
    p.wait(timeout=15)
except Exception:
    p.kill()

print("\n=== V1.3.5 PROBE:", "ALL_PASS" if not failures else f"FAIL {failures}", "===")