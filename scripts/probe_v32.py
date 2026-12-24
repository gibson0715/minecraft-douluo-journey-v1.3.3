# -*- coding: utf-8 -*-
"""v32 探针：荣耀封号（服务端权威校验 + JSON 持久化 + 重启加载 + 清除），假人 Tester。"""
import json, subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_v32.log"
TITLE_FILE = SRV / "world" / "douluo_honor_titles.json"
P = "Tester"

if TITLE_FILE.exists():
    TITLE_FILE.unlink()


def run_server(script):
    p = subprocess.Popen([JAVA, "-Ddouluo.title.debug=true", "-Ddouluo.boss.debug=true", "-Xmx2G",
                          "-jar", "fabric-server-launch.jar", "nogui"],
                         cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                         errors="replace", bufsize=1)
    lines = []

    def reader():
        with open(LOG, "a", encoding="utf-8") as f:
            for line in p.stdout:
                lines.append(line.rstrip("\n"))
                f.write(line)
                f.flush()

    threading.Thread(target=reader, daemon=True).start()
    t0 = time.time()
    while time.time() - t0 < 300 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("server started in", round(time.time() - t0, 1), "s", flush=True)
    time.sleep(7.0)

    def send(cmd, wait=0.25):
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
        time.sleep(wait)

    def marker(tag, extra_lines):
        send("say @@MARK " + tag, 0.2)
        time.sleep(0.3)
        # 记录当前日志行号，汇总时按 marker 切片读取
        return len(lines)

    script(p, send, lines, marker)

    send("stop", 1.2)
    time.sleep(2.0)
    try:
        p.wait(timeout=20)
    except Exception:
        p.kill()


def spawn_tester(send):
    send("scoreboard objectives add dl_probe dummy", 0.15)
    send(f"player {P} kill", 0.2)
    send("execute in minecraft:overworld run forceload add 96 96 112 112", 1.2)
    send("execute in minecraft:overworld run fill 98 149 98 112 149 112 minecraft:stone", 0.35)
    send("execute in minecraft:overworld run fill 98 150 98 112 156 112 minecraft:air", 0.3)
    send(f"execute in minecraft:overworld positioned 105.5 150 105.5 run player {P} spawn", 2.2)
    for cmd in [f"scoreboard players set {P} dl_awakened 1", f"scoreboard players set {P} dl_power 90",
                f"scoreboard players set {P} dl_cap 300", f"scoreboard players set {P} dl_rings 9",
                f"scoreboard players set {P} dl_wuhun 1", f"scoreboard players set {P} dl_joined 1"]:
        send(cmd, 0.08)
    time.sleep(0.6)


def pass1(p, send, lines, marker):
    send("say @@V32_PASS1_START", 0.3)
    spawn_tester(send)

    # 1) 未达标：89 级 + 9 环 → 拒绝
    send(f"scoreboard players set {P} dl_power 89", 0.1)
    send("douluotitle set Tester 渐渐", 0.5)
    # 2) 未达标：90 级 + 8 环 → 拒绝
    send(f"scoreboard players set {P} dl_power 90", 0.1)
    send(f"scoreboard players set {P} dl_rings 8", 0.1)
    send("douluotitle set Tester 渐渐", 0.5)
    # 3) 未觉醒：90 级 + 9 环 + awakened 0 → 拒绝
    send(f"scoreboard players set {P} dl_rings 9", 0.1)
    send(f"scoreboard players set {P} dl_awakened 0", 0.1)
    send("douluotitle set Tester 渐渐", 0.5)
    send(f"scoreboard players set {P} dl_awakened 1", 0.1)

    # 4) 达标：渐渐 → 接受
    send("douluotitle set Tester 渐渐", 0.6)
    print("after accept 渐渐 file:", TITLE_FILE.read_text(encoding="utf-8") if TITLE_FILE.exists() else "MISSING", flush=True)

    # 5) 非法输入：空格 / § / 5 字 / 恰为斗罗 → 全部拒绝
    send("douluotitle set Tester 渐渐 斗罗", 0.4)
    send("douluotitle set Tester §c渐渐", 0.4)
    send("douluotitle set Tester 五个字的前缀", 0.4)
    send("douluotitle set Tester 斗罗", 0.4)

    # 6) 输入带后缀「小舞斗罗」→ 规范化为「小舞」，显示小舞斗罗
    send("douluotitle set Tester 小舞斗罗", 0.6)
    print("after accept 小舞斗罗 file:", TITLE_FILE.read_text(encoding="utf-8") if TITLE_FILE.exists() else "MISSING", flush=True)

    # 7) 清除 → 文件为空
    send("douluotitle clear Tester", 0.6)
    print("after clear file:", TITLE_FILE.read_text(encoding="utf-8") if TITLE_FILE.exists() else "MISSING", flush=True)

    # 8) 重新设置「渐渐」并关服，供重启持久化验证
    send("douluotitle set Tester 渐渐", 0.6)
    print("before stop file:", TITLE_FILE.read_text(encoding="utf-8") if TITLE_FILE.exists() else "MISSING", flush=True)
    send(f"player {P} kill", 0.2)
    send("execute in minecraft:overworld run forceload remove all", 0.2)


def pass2(p, send, lines, marker):
    send("say @@V32_PASS2_START", 0.3)
    spawn_tester(send)
    send("douluotitle clear Tester", 0.6)
    print("after restart+clear file:", TITLE_FILE.read_text(encoding="utf-8") if TITLE_FILE.exists() else "MISSING", flush=True)
    send(f"player {P} kill", 0.2)
    send("execute in minecraft:overworld run forceload remove all", 0.2)


if LOG.exists():
    LOG.unlink()
run_server(pass1)
print("---- restarting ----", flush=True)
run_server(pass2)

log = LOG.read_text(encoding="utf-8", errors="replace")
print("\n===== v32 HONOR TITLE SUMMARY =====")
honor = [l for l in log.split("\n") if "[HonorTitle]" in l]
for l in honor:
    print("HONOR:", l.split("]: ", 1)[-1].strip())
for pat in ["Failed to load function", "Unknown function", "ERROR", "Exception", "Failed to handle packet", "Mixin"]:
    hits = [l for l in log.split("\n") if pat in l]
    print("LOG", pat, "hits:", len(hits), ("| " + hits[0][:180]) if hits else "")