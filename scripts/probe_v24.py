# -*- coding: utf-8 -*-
"""v24 探针（第二轮修正）：
A. SlimeEntityMixin 对照组——带 dl_ 标签的史莱姆死亡不分裂，普通史莱姆仍分裂；
B. 用正式存档的星斗大森林区域（r.3.0.mca，NO_LEAVES 高度图为空/384）构造迷你世界，
   假人 Bot 站到 (2008, 82, 440) 后等待 ~10s，验证 SoulBeastManager 能否自然刷出魂兽并挂上模型。
   结束后把迷你世界的 entities/ 与 region/r.3.0.mca 复制出来供离线校验落脚点，再恢复 server_test 原世界。
"""
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRV = ROOT / "work_gameplay" / "server_test"
REAL = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v24b.log"
WORLD = SRV / "world"
BAK = SRV / "world_bak_v24"
SNAP = SRV / "probe_v24_snapshot"

# ---------- 构造迷你世界（只读正式存档）----------
if BAK.exists():
    shutil.rmtree(BAK)
WORLD.rename(BAK)
try:
    WORLD.mkdir(parents=True)
    shutil.copy2(REAL / "level.dat", WORLD / "level.dat")
    if (REAL / "level.dat_old").exists():
        shutil.copy2(REAL / "level.dat_old", WORLD / "level.dat_old")
    (WORLD / "region").mkdir()
    shutil.copy2(REAL / "region" / "r.3.0.mca", WORLD / "region" / "r.3.0.mca")
    shutil.copytree(DIST / "saves" / "斗罗大陆" / "datapacks", WORLD / "datapacks")
    print("mini world ready, r.3.0.mca bytes =", (WORLD / "region" / "r.3.0.mca").stat().st_size, flush=True)

    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", bufsize=1)
    lines = []

    def reader():
        with open(LOG, "w", encoding="utf-8") as f:
            for line in p.stdout:
                lines.append(line.rstrip("\n"))
                f.write(line)
                f.flush()

    threading.Thread(target=reader, daemon=True).start()
    start = time.time()
    while time.time() - start < 300 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("started", round(time.time() - start, 1), flush=True)

    def send(cmd, wait=0.25):
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
        time.sleep(wait)

    def count(tag, selector):
        send("say @@COUNT " + tag)
        send("scoreboard players set #c dl_probe -1", 0.1)
        send("execute store result score #c dl_probe if entity " + selector, 0.15)
        send("scoreboard players get #c dl_probe", 0.2)

    time.sleep(8.0)
    send("say @@START")
    send("gamerule doMobSpawning false", 0.3)
    send("scoreboard objectives add dl_probe dummy", 0.2)

    # ---------- A. 史莱姆分裂对照组（放在正式存档已存在的区块 125,27 高空，无需生成新区块）----------
    send("say @@A_SLIME")
    send("forceload add 2000 432 2015 447", 4.0)  # 区块 (125,27) 已有地形文件，从磁盘加载很快
    send('summon minecraft:slime 2006.0 160.0 436.0 {Size:4,NoAI:1b,NoGravity:1b,Tags:["dl_probe"]}', 0.4)
    send('summon minecraft:slime 2010.0 160.0 436.0 {Size:4,NoAI:1b,NoGravity:1b}', 0.4)
    time.sleep(0.5)
    count("A_BEFORE_TAGGED", "@e[type=minecraft:slime,x=2006,y=160,z=436,distance=..4]")
    count("A_BEFORE_PLAIN", "@e[type=minecraft:slime,x=2010,y=160,z=436,distance=..4]")
    send("execute as @e[type=minecraft:slime,tag=dl_probe] run damage @s 10000 minecraft:out_of_world", 0.3)
    send("execute as @e[type=minecraft:slime,x=2010,y=160,z=436,distance=..4] run damage @s 10000 minecraft:out_of_world", 0.3)
    time.sleep(0.8)
    count("A_AFTER_TAGGED(..40)", "@e[type=minecraft:slime,x=2006,y=160,z=436,distance=..40]")
    count("A_AFTER_PLAIN(..40)", "@e[type=minecraft:slime,x=2010,y=160,z=436,distance=..40]")
    send("say @@A_END")

    # ---------- B. 星斗大森林真实地形自然刷魂兽 ----------
    send("say @@B_START")
    send("execute in minecraft:overworld if biome 2008 70 440 douluo:xingdou_forest run say @@B_BIOME_FOREST")
    send("execute in minecraft:overworld positioned 2008.5 82.0 440.5 run player Bot spawn", 2.5)
    send("execute in minecraft:overworld run data get entity Bot Pos", 0.15)
    send("execute in minecraft:overworld run tp Bot 2008.5 82.0 440.5", 0.5)
    time.sleep(11.0)
    send("execute in minecraft:overworld run data get entity Bot Pos", 0.15)
    count("B_BEASTS_T11", "@e[type=!player,tag=dl_soulbeast]")
    count("B_MODELS_T11", "@e[tag=dl_soulbeast_model]")
    send("execute in minecraft:overworld positioned as Bot store result score #nn dl_probe if entity @e[type=!player,tag=dl_soulbeast,distance=..96]", 0.15)
    send("scoreboard players set #nn dl_probe -1", 0.1)
    send("execute in minecraft:overworld positioned as Bot store result score #nn dl_probe if entity @e[type=!player,tag=dl_soulbeast,distance=..96]", 0.15)
    send("scoreboard players get #nn dl_probe", 0.2)
    send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.2)
    send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].id", 0.2)
    send("execute in minecraft:overworld run data get entity @e[tag=dl_soulbeast,limit=1] Passengers[0].Tags", 0.2)
    send("say @@B_WAIT_7S", 7.0)
    count("B_BEASTS_T18", "@e[type=!player,tag=dl_soulbeast]")
    count("B_MODELS_T18", "@e[tag=dl_soulbeast_model]")
    send("say @@B_DONE")

    send("player Bot kill", 0.4)
    send("forceload remove 2000 432 2015 447", 0.3)
    send("stop", 1.0)
    try:
        p.wait(timeout=90)
    except Exception:
        p.kill()
    print("exit", p.returncode, flush=True)

    # 留存迷你世界的实体存档与区域文件，供离线校验落脚点
    if SNAP.exists():
        shutil.rmtree(SNAP)
    SNAP.mkdir(parents=True)
    if (WORLD / "entities").exists():
        shutil.copytree(WORLD / "entities", SNAP / "entities")
    if (WORLD / "region" / "r.3.0.mca").exists():
        shutil.copy2(WORLD / "region" / "r.3.0.mca", SNAP / "r.3.0.mca")
    print("snapshot saved", SNAP, flush=True)

    print("\n===== FILTERED OUTPUT =====", flush=True)
    pat = re.compile(r"@@|has -?\d+ \[dl_probe\]|Summoned|Applied|Teleported|entity data|Bot|Marked", re.I)
    for l in lines:
        if pat.search(l):
            print(l[:300])
finally:
    # 恢复原测试服世界
    if WORLD.exists():
        shutil.rmtree(WORLD, ignore_errors=True)
    if BAK.exists():
        BAK.rename(WORLD)
    print("restored server_test world", flush=True)