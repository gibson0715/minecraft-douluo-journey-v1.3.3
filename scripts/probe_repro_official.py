# -*- coding: utf-8 -*-
"""用正式存档副本在无头服务器上复刻用户登录+放技能，观察是否出现 4016 群 / boss 模型。"""
import shutil, subprocess, threading, time
from pathlib import Path

REPRO = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_repro")
ST = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
OFF = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = REPRO / "probe_repro.log"
NAME = "jianjian000"


def prep():
    REPRO.mkdir(parents=True, exist_ok=True)
    for f in ["eula.txt", "fabric-server-launch.jar", "fabric-server-launcher.properties", "server.jar"]:
        shutil.copy2(ST / f, REPRO / f)
    props = (ST / "server.properties").read_text(encoding="utf-8")
    props = props.replace("simulation-distance=2", "simulation-distance=4")
    (REPRO / "server.properties").write_text(props, encoding="utf-8")
    if not (REPRO / "mods").exists():
        shutil.copytree(ST / "mods", REPRO / "mods")
    w = REPRO / "world"
    if w.exists():
        shutil.rmtree(w)
    w.mkdir()
    shutil.copy2(OFF / "level.dat", w / "level.dat")
    for d in ["data", "datapacks", "playerdata"]:
        shutil.copytree(OFF / d, w / d)
    shutil.copytree(OFF / "dimensions" / "douluo" / "boss_arena", w / "dimensions" / "douluo" / "boss_arena")
    print("prep done", flush=True)


if __name__ == "__main__":
    prep()
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(REPRO),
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
    t0 = time.time()
    while time.time() - t0 < 300 and not any("Done (" in l for l in lines):
        if p.poll() is not None:
            break
        time.sleep(0.5)
    print("server started", round(time.time() - t0, 1), flush=True)
    time.sleep(2)

    def send(cmd, wait=1.0):
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
        time.sleep(wait)

    def query(selector, label):
        send(f"scoreboard players set #cnt dl_probe 0", 1.0)
        send(f"execute in douluo:boss_arena store result score #cnt dl_probe if entity {selector}", 1.0)
        send("scoreboard players get #cnt dl_probe", 1.0)

    send("gamerule doMobSpawning false", 1.0)
    send("scoreboard objectives add dl_probe dummy", 1.0)
    send("scoreboard players set #arena dl_arena_busy 0", 0.5)
    send("execute in douluo:boss_arena run forceload add -64 -96 48 48", 3.0)
    print(">>> spawn player", flush=True)
    send(f"player {NAME} spawn", 4.0)
    for cmd in [
        f"execute in douluo:boss_arena run tp {NAME} -25.35 26 -54.39",
        f"scoreboard players set {NAME} dl_awakened 1",
        f"scoreboard players set {NAME} dl_wuhun 6",
        f"scoreboard players set {NAME} dl_rings 9",
        f"scoreboard players set {NAME} dl_power 99",
        f"scoreboard players set {NAME} dl_cap 99",
        f"scoreboard players set {NAME} dl_realm 9",
        f"scoreboard players set {NAME} dl_mana 218",
        f"scoreboard players set {NAME} dl_mana_max 218",
        f"scoreboard players set {NAME} dl_trigger 0",
        f"scoreboard players set {NAME} dl_cd_skill1 0",
        f"scoreboard players set {NAME} dl_cd_skill2 0",
        f"scoreboard players set {NAME} dl_cd_skill3 0",
        f"scoreboard players set {NAME} dl_cd_skill4 0",
    ]:
        send(cmd, 0.4)
    time.sleep(4)
    print("STATE BEFORE", flush=True)
    query("@e[type=item_display]", "pre_total")
    query("@e[type=item_display,tag=dl_boss_model]", "pre_bm")
    query("@e[type=item_display,nbt={item:{tag:{CustomModelData:4016}}}]", "pre_4016")
    for c in [41, 42, 43, 44, 41, 42]:
        print(f">>> trigger {c}", flush=True)
        send(f"scoreboard players set {NAME} dl_trigger {c}", 1.0)
        for i in range(3):
            query("@e[type=item_display]", f"t{c}_{i}_tot")
            query("@e[type=item_display,tag=dl_boss_model]", f"t{c}_{i}_bm")
            query("@e[type=item_display,nbt={item:{tag:{CustomModelData:4016}}}]", f"t{c}_{i}_4016")
            time.sleep(2.5)
    send("stop", 0.5)
    try:
        p.wait(timeout=180)
    except Exception:
        p.kill()
    print("exit", p.returncode)
    for l in lines:
        if any(k in l for k in ["#cnt has", "Can't keep up", "logged in", "joined", "left the game", "Dropping", "Stopping the server"]):
            print(l[:200])