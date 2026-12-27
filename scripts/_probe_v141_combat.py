# -*- coding: utf-8 -*-
"""V1.4.1 双模式探针：无头服务器验证战斗态（dl_combat）与交互屏蔽。
1) 探索态：原版右键使用物品（雪球）正常投掷
2) 按 G 开启武魂（wuhun/on）→ dl_combat=1 + dl_wuhun_on 标签 → 右键使用物品被服务端拦截
3) dl_combat 每秒按 dl_wuhun_on 自愈（被改为 0 后 1 秒内恢复 1）
4) 再按 G（wuhun/toggle）→ dl_combat=0、标签清除、探索态物品使用恢复
5) 死亡（doImmediateRespawn 立刻重生）→ 战斗态自动退出（dl_combat=0 且无 dl_wuhun_on）
"""
import re
import subprocess
import threading
import time
from pathlib import Path

WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
OUT = WP / "_probe_v141_out.txt"
lines = []
failures = []
P = "@a[tag=probe_p]"


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)[:300]) if detail else ""), flush=True)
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
while time.time() - t0 < 260 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
check("server_started", any("Done (" in l for l in lines), round(time.time() - t0, 1))
time.sleep(8.0)


def send(cmd, wait=0.35):
    i = len(lines)
    p.stdin.write(cmd + "\n")
    p.stdin.flush()
    time.sleep(wait)
    return lines[i:]


def out(cmd, wait=0.5):
    return "\n".join(send(cmd, wait))


def get_score(obj):
    """读取假人实体（@s，名字 Mp4）自己的计分板分数，避免与离线同名小写 holder 混淆。"""
    s = out(f"execute as {P} run scoreboard players get @s {obj}", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else None


def set_score(obj, val):
    send(f"scoreboard players set {P} {obj} {val}", 0.12)


def count(selector):
    send("scoreboard players set #probe probe_obj 0", 0.1)
    send(f"execute as @e[{selector}] run scoreboard players add #probe probe_obj 1", 0.45)
    s = out("scoreboard players get #probe probe_obj", 0.3)
    m = re.search(r"has (-?\d+)", s)
    return int(m.group(1)) if m else 0


def tags_of():
    return out("data get entity @a[tag=probe_p,limit=1] Tags", 0.4)


def use_once():
    # Carpet: /player <名字> use once（fake player 名字按日志为 Mp4）
    send("player Mp4 use once", 0.6)


def count_snowballs():
    s = out("execute if entity @e[type=minecraft:snowball]", 0.3)
    m = re.search(r"count: (\d+)", s)
    return int(m.group(1)) if m else 0


def use_and_count(tries=4):
    """Carpet 右键使用一次主手雪球 → 数场上雪球实体（服务端拦截则不产生实体 → 0）。
    投出后 10 tick 左右才落地，0.28s 内读数为 1；多次重试抵消偶发时序。"""
    for _ in range(tries):
        send("kill @e[type=minecraft:snowball]", 0.15)
        send("player Mp4 use once", 0.28)
        c = count_snowballs()
        if c > 0:
            send("kill @e[type=minecraft:snowball]", 0.1)
            return 1
    return 0


send("gamerule sendCommandFeedback true", 0.2)
send("gamerule doImmediateRespawn true", 0.2)
send("scoreboard objectives add probe_obj dummy", 0.2)
send("player Mp4 spawn", 2.5)
time.sleep(0.8)
send(f"tag {P} add probe_p", 0.3)
send(f"gamemode survival {P}", 0.2)
send(f"effect give {P} minecraft:resistance 999 4 true", 0.3)
send(f"tp {P} 0 90 0 0 0", 0.8)
send(f"tag {P} remove dl_wuhun_on", 0.1)
send(f"tag {P} remove dl_weapon_on", 0.1)
send(f"tag {P} remove dl_weapon_w1", 0.1)
send(f"tag {P} remove dl_absorbing", 0.1)
alive0 = "Test passed" in out(f"execute if entity {P}", 0.4)
check("fake_player_ready", alive0)

# 0) 数据包已建 dl_combat 计分板
objs = out("scoreboard objectives list", 0.4)
check("objective_dl_combat_exists", "dl_combat" in objs)

# 1) 探索态：右键使用物品（雪球投掷）正常
send("kill @e[type=minecraft:snowball]", 0.3)
send(f"item replace entity {P} weapon.mainhand with minecraft:snowball 16", 0.3)
e1 = use_and_count()
check("explore_item_use_allowed", e1 == 1, e1)

# 2) 按 G 开启武魂 → 战斗态
set_score("dl_awakened", 1)
set_score("dl_wuhun", 1)
set_score("dl_power", 20)
set_score("dl_combat", 0)
send(f"execute as {P} run function douluo:gameplay/wuhun/on", 1.0)
tg = tags_of()
check("combat_on_tag", "dl_wuhun_on" in tg, tg[-200:])
c1 = get_score("dl_combat")
check("combat_score_on", c1 == 1, c1)

# 战斗态：右键使用物品被服务端拦截（雪球不再被投出，使用统计不变）
send(f"item replace entity {P} weapon.mainhand with minecraft:snowball 16", 0.25)
b1 = use_and_count()
check("combat_item_use_blocked", b1 == 0, b1)

# 3) 自愈：dl_combat 被改 0 后每秒同步会改回 1
set_score("dl_combat", 0)
time.sleep(2.0)
c2 = get_score("dl_combat")
check("combat_score_self_heal", c2 == 1, c2)

# 4) 再按 G → 退出战斗态
send(f"execute as {P} run function douluo:gameplay/wuhun/toggle", 0.9)
c3 = get_score("dl_combat")
tg3 = tags_of()
check("toggle_off_clears_combat", c3 == 0 and "dl_wuhun_on" not in tg3, (c3, tg3[-160:]))
send(f"item replace entity {P} weapon.mainhand with minecraft:snowball 16", 0.25)
e2 = use_and_count()
check("explore_item_use_restored", e2 == 1, e2)

# 5) 死亡退出：重新进入战斗态后 /kill，立刻重生应自动收回武魂
send(f"execute as {P} run function douluo:gameplay/wuhun/on", 1.0)
check("combat_reentered", get_score("dl_combat") == 1, get_score("dl_combat"))
send("kill Mp4", 1.0)
time.sleep(2.5)
alive = "Test passed" in out(f"execute if entity {P}", 0.5)
if not alive:
    send("player Mp4 spawn", 2.0)
    alive = "Test passed" in out(f"execute if entity {P}", 0.5)
c4 = get_score("dl_combat")
tg4 = tags_of()
check("death_clears_combat", alive and c4 == 0 and "dl_wuhun_on" not in tg4, (alive, c4, tg4[-160:]))

send("player Mp4 kill", 0.5)
send("stop", 2.0)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()
OUT.write_text("\n".join(lines), encoding="utf-8")
print("FAILURES:", failures if failures else "NONE")