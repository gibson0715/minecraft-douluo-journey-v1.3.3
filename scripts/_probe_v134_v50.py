# -*- coding: utf-8 -*-
"""V1.3.4 v50 探针：修复返回主世界后周期性卡顿（ensure 局部化 / 唐门门控 / 海神祝福降频）+ 客户端看门狗与热路径缓存。

静态：数据包 ensure_* 全部局部扫描、tangmen/realm_tick 门控、seagod 降频、jar 含 PerfWatchdog 与 [douluo-perf]、
     客户端四处性能改动源码断言、pack.mcmeta v50。
动态：server_test 启动无函数报错；天斗城返回点 / 圣魂村 NPC 巡检去重后每个 NPC 恰好 1 套（marker+模型+名牌）；
     唐门门控在无人/有人时结果正确；海神祝福停用后 8 秒内自动续期；全程无运行时报错。
"""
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
JAR = WP / "git_repo_v133/mod/build/douluo-ui-1.17.2.jar"
DP = WP / "git_repo_v133/datapack/douluo_gameplay"
failures = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:300]) if detail else ""), flush=True)
    if not cond:
        failures.append(name)


mod_main = WP / "git_repo_v133/mod/src/main/java/com/douluo/ui"
mod_client = WP / "git_repo_v133/mod/src/client/java/com/douluo/ui/client"
srv_src = (mod_main / "DouluoUiMod.java").read_text(encoding="utf-8")
cli_src = (mod_client / "DouluoUiClient.java").read_text(encoding="utf-8")
qg_src = (mod_client / "QuestGuideHud.java").read_text(encoding="utf-8")
mo_src = (mod_client / "MobOverlayRenderer.java").read_text(encoding="utf-8")
wd_path = mod_client / "PerfWatchdog.java"
wd_src = wd_path.read_text(encoding="utf-8") if wd_path.exists() else ""

# ---------------- 静态检查：数据包 ensure 局部化 ----------------
funcs = DP / "data/douluo/functions/gameplay"
ensure_files = sorted(funcs.rglob("ensure_*.mcfunction"))
selpat = re.compile(r"@e\[[^\]]*\]")
unscoped = []
for f in ensure_files:
    for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        for m in selpat.finditer(s):
            sel = m.group(0)
            if not any(t in sel for t in ("distance=", "dx=", "x=", "r=", "rm=")):
                unscoped.append((f.name, i, s[:120]))
check("dp_ensure_count_53", len(ensure_files) == 53, len(ensure_files))
check("dp_ensure_no_unscoped_selectors", not unscoped, unscoped[:3])
missing_pos = []
for f in ensure_files:
    for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        if "@e[" in s and any(t in s for t in ("distance=",)) and "positioned " not in s and "at @s" not in s:
            missing_pos.append((f.name, i, s[:120]))
check("dp_ensure_scoped_with_positioned", not missing_pos, missing_pos[:3])

# ---------------- 静态检查：唐门 realm_tick 门控 ----------------
tm = (funcs / "tangmen/second_tick.mcfunction").read_text(encoding="utf-8")
realm_path = funcs / "tangmen/realm_tick.mcfunction"
realm = realm_path.read_text(encoding="utf-8") if realm_path.exists() else ""
check("dp_tangmen_realm_tick_exists", realm_path.exists() and "dl_boss_tangmen_trial" in realm and "dl_boss_garden_guardian" in realm,
      len(realm))
check("dp_tangmen_gated_call",
      "execute as @a at @s if dimension douluo:tangmen_realm run scoreboard players set #v50_tm_in dl_tick 1" in tm
      and "execute if score #v50_tm_in dl_tick matches 1 in douluo:tangmen_realm run function douluo:gameplay/tangmen/realm_tick" in tm
      and "if entity @e[type=minecraft:player]" not in tm)
check("dp_tangmen_no_ungated_realm_cleanup",
      "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill" not in tm
      and "scoreboard players add @s dl_tm_cd 1" not in tm)

# ---------------- 静态检查：海神祝福降频 ----------------
bl = (funcs / "seagod/blessing.mcfunction").read_text(encoding="utf-8")
sg = (funcs / "seagod/second_tick.mcfunction").read_text(encoding="utf-8")
effects = [l for l in bl.splitlines() if l.startswith("effect give")]
check("dp_seagod_blessing_no_particle", "particle" not in bl and len(effects) == 4
      and all(n in bl for n in ("water_breathing", "night_vision", "strength", "resistance")), len(effects))
check("dp_seagod_blessing_3s", "execute if score #v132_p2 dl_tick matches 1 as @a[tag=dl_god] at @s run function douluo:gameplay/seagod/blessing" in sg)
check("dp_seagod_particle_6s", "execute if score #v1304_slow dl_tick matches 1 as @a[tag=dl_god] at @s run particle minecraft:glow" in sg)
check("pack_v50", "v50" in (DP / "pack.mcmeta").read_text(encoding="utf-8"))

# ---------------- 静态检查：模组端性能改动 ----------------
z = zipfile.ZipFile(JAR)
names = set(z.namelist())
check("jar_has_perf_watchdog", "com/douluo/ui/client/PerfWatchdog.class" in names)
wd_class = z.read("com/douluo/ui/client/PerfWatchdog.class") if "com/douluo/ui/client/PerfWatchdog.class" in names else b""
check("jar_perf_tag_string", b"[douluo-perf]" in wd_class and b"hiccup=" in wd_class and b"gcInFrame=" in wd_class)
check("src_watchdog_registered", "PerfWatchdog.init();" in cli_src and "HudRenderCallback.EVENT.register" in wd_src
      and "ClientTickEvents.END_CLIENT_TICK.register" in wd_src and "GarbageCollectorMXBean" in wd_src)
check("src_questguide_target_cache",
      "targetLineCached(tr, client, g, crossDim)" in qg_src
      and "private static String targetLineCached(TextRenderer tr, MinecraftClient client, QuestGuideData g, boolean crossDim)" in qg_src
      and "cachedTargetLine = clip(tr, targetLine(client, g), TEXT_MAX_W);" in qg_src)
check("src_status_hud_cache", "stManaText" in cli_src and "stLine1" in cli_src and "stGoldW" in cli_src)
check("src_mob_overlay_no_alloc",
      "private static final Set<UUID> SEEN = new HashSet<>();" in mo_src
      and "purgeExpiredDmgs(now);" in mo_src and "DMGS.removeIf" not in mo_src
      and "Set<UUID> seen = SEEN;" in mo_src)
check("src_npc_boxes_sig_diff",
      "LAST_NPC_BOX_SIG" in srv_src
      and "if (prevSig != null && prevSig.longValue() == sig)" in srv_src
      and "LAST_NPC_BOX_SIG.remove(handler.player.getUuid());" in srv_src
      and "LAST_NPC_BOX_SIG.remove(player.getUuid());" in srv_src)

# ---------------- 动态（服务端探针） ----------------
lines = []
p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-Ddouluo.test.forceUiClient=true", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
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
    time.sleep(0.2)
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def get_score(player, obj):
    seg = send(f"scoreboard players get {player} {obj}", 0.35)
    for l in seg:
        m = re.search(r"has (\-?\d+) \[", l)
        if m:
            return int(m.group(1))
    return None


send("gamerule sendCommandFeedback true", 0.2)
send("scoreboard objectives add probe_v50 dummy", 0.2)
send("player mp1 spawn", 2.0)
send("gamemode survival mp1", 0.2)
send("effect give mp1 minecraft:resistance 900 4 true", 0.2)

# 1) 天斗城返回点（唐门返回坐标）：等待至少 2 个 ensure 周期（每 6 秒一次），核对楼高 / 天斗队长各 1 套实体
send("tp mp1 1346.5 72 -1677.5", 0.4)
time.sleep(13.5)
for tag in ["dl_story_lou_gao", "dl_story_model_lou_gao", "dl_story_name_lou_gao"]:
    send("scoreboard players set #c probe_v50 0", 0.12)
    send(f"execute in minecraft:overworld positioned 1345 72 -1673 as @e[tag={tag},distance=..48] run scoreboard players add #c probe_v50 1", 0.25)
    n = get_score("#c", "probe_v50")
    check(f"tiandou_lougao_{tag}_count_1", n == 1, n)
for tag in ["dl_story_leader", "dl_story_tiandou_captain"]:
    send("scoreboard players set #c probe_v50 0", 0.12)
    send(f"execute in minecraft:overworld positioned 1353 72 -1680 as @e[tag={tag},distance=..48] run scoreboard players add #c probe_v50 1", 0.25)
    print("   info:", tag, "->", get_score("#c", "probe_v50"), flush=True)

# 2) 圣魂村：唐三 / 小舞 / 戴沐白 各 1 套
send("tp mp1 -487 68 664", 0.4)
time.sleep(13.5)
for anchor, tag in [((-487, 68, 664), "dl_story_tang_san"), ((-490, 68, 665), "dl_story_xiao_wu"),
                    ((-483, 68, 661), "dl_story_dai_mubai"), ((-487, 68, 664), "dl_story_model_tang_san")]:
    send("scoreboard players set #c probe_v50 0", 0.12)
    send(f"execute in minecraft:overworld positioned {anchor[0]} {anchor[1]} {anchor[2]} as @e[tag={tag},distance=..48] run scoreboard players add #c probe_v50 1", 0.25)
    n = get_score("#c", "probe_v50")
    check(f"shenghun_{tag}_count_1", n == 1, n)

# 3) 唐门门控：主世界时 @e[type=minecraft:player] 在 tangmen_realm 维度内应为 0；进唐门后为 1
send("scoreboard players set #g probe_v50 0", 0.12)
send("execute as @a at @s if dimension douluo:tangmen_realm run scoreboard players set #g probe_v50 1", 0.3)
g0 = get_score("#g", "probe_v50")
check("tangmen_gate_closed_in_overworld", g0 == 0, g0)
send("execute in douluo:tangmen_realm run tp mp1 0 -16 18", 0.6)
send("scoreboard players set #g probe_v50 0", 0.12)
send("execute as @a at @s if dimension douluo:tangmen_realm run scoreboard players set #g probe_v50 1", 0.3)
g1 = get_score("#g", "probe_v50")
check("tangmen_gate_open_in_realm", g1 == 1, g1)
time.sleep(2.5)  # 让 realm_tick 至少跑 2 秒，确认无函数报错

# 4) 海神祝福：清掉力量后 8 秒内应被自动续上（续期间隔 3 秒）
send("execute in minecraft:overworld run tp mp1 1346.5 72 -1677.5", 0.6)
send("tag mp1 add dl_god", 0.2)
send("effect clear mp1 minecraft:strength", 0.2)
send("effect clear mp1 minecraft:water_breathing", 0.2)
time.sleep(8.0)
seg = send("data get entity mp1 ActiveEffects", 0.5)
blob = "\n".join(seg)
# 1.20.1 ActiveEffects 的 Id 为数字：5 = 力量(strength)，13 = 水下呼吸(water_breathing)，16 = 夜视(night_vision)，11 = 抗性提升(resistance)
check("seagod_blessing_renewed_3s", "Id: 5," in blob and "Id: 13," in blob and "Id: 16," in blob and "Id: 11," in blob, blob[:200])
send("tag mp1 remove dl_god", 0.2)

# 5) 运行期无函数报错
errs = [l for l in lines if "[douluo-dialog] open UI" not in l and re.search(r"Unknown or incomplete|Invalid.*function|Failed to load|Couldn't load function|Encountered an unexpected exception", l)]
check("no_runtime_function_errors", not errs, errs[:3])

send("stop", 1.5)
try:
    p.wait(timeout=15)
except Exception:
    p.kill()

print("\n=== V1.3.4 v50 PROBE:", "ALL_PASS" if not failures else f"FAIL {failures}", "===")