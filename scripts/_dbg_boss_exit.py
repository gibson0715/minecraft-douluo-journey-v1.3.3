# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
WP = Path(r"D:\Users\32088\桌面\mc\work_gameplay")
SRV = WP / "server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []
p = subprocess.Popen([JAVA, "-Xms1G", "-Xmx2G", "-jar", str(SRV / "fabric-server-launch.jar"), "nogui"],
                     cwd=str(SRV), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                     text=True, encoding="utf-8", errors="replace", bufsize=1)
def reader():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=reader, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 240 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", round(time.time() - t0, 1)); time.sleep(7)
def send(cmd, wait=0.4):
    i = len(lines); p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait); return lines[i:]
def q(cmd, w=0.45): return " | ".join(send(cmd, w))

send("gamerule sendCommandFeedback true", 0.2)
send("player mp1 spawn", 2.5); time.sleep(0.8)
send("gamemode survival mp1", 0.2)
send("effect give mp1 resistance 9999 4", 0.2)
send("tag mp1 remove dl_in_arena", 0.2)
send("scoreboard players set mp1 dl_trigger 0", 0.2)
send("function douluo:gameplay/boss/arena_reset", 0.6)
send("scoreboard players set #arena dl_arena_boss 5", 0.2)
send("tag mp1 add dl_in_arena", 0.2)
send("execute in douluo:boss_arena run tp mp1 0.5 26 0.5 0 0", 0.5)
send("scoreboard players set #arena dl_arena_busy 1", 0.2)
print("BEFORE:", q("scoreboard players get #arena dl_arena_boss"), "||", q("scoreboard players get #arena dl_arena_stage"), "||", q("scoreboard players get #arena dl_arena_busy"), "||", q("data get entity mp1 Dimension"), "||", q("data get entity mp1 Tags"))
send("scoreboard players set mp1 dl_trigger 900", 0.3)
print("T+0.3:", q("data get entity mp1 Dimension"), "||", q("data get entity mp1 Pos"), "||", q("data get entity mp1 Tags"))
time.sleep(1.0)
print("T+1.3:", q("data get entity mp1 Dimension"), "||", q("data get entity mp1 Pos"))
print("SCORES:", q("scoreboard players get #arena dl_arena_boss"), "||", q("scoreboard players get #arena dl_arena_busy"))
errs = [l for l in lines if "Failed" in l or "Unknown" in l or "error" in l.lower()]
print("ERRS:", errs[:5])
p.stdin.write("stop\n"); p.stdin.flush()
try: p.wait(timeout=30)
except Exception: p.kill()