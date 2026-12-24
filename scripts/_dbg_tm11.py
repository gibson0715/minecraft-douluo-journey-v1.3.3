# -*- coding: utf-8 -*-
# tm11：验证“第24行 kill boss_arena 里残留 dl_boss”是否才是触发链起点
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm11_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
n0 = len(lines)
def cmd(c, w=0.2):
    lines.append(">>> " + c)
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player mp1 spawn", 3.0)
cmd("gamemode survival mp1", .3)
cmd("effect give mp1 minecraft:resistance 9999 4", .3)
cmd("scoreboard players set mp1 dl_power 99", .2)
cmd("execute in douluo:tangmen_realm run tp mp1 -40.5 -16 -56.5 90 0", .5)
time.sleep(9.0)
# 关键：先把 boss_arena 里的 dl_boss 清干净，再继续
cmd("execute in douluo:boss_arena run kill @e[type=!minecraft:player,tag=dl_boss]", 0.5)
cmd("execute in douluo:boss_arena run kill @e[tag=dl_boss_fx]", 0.3)
cmd("execute in douluo:boss_arena run kill @e[type=item_display,tag=dl_boss_model]", 0.3)
cmd("execute in douluo:boss_arena run kill @e[type=marker,tag=dl_boss_anchor]", 0.3)
cmd("execute in douluo:tangmen_realm run kill @e[type=vindicator]", 0.3)
time.sleep(0.5)
cmd("execute in douluo:boss_arena run execute if entity @e[tag=dl_boss] run say ARENA_STILL_HAS_BOSS", 0.3)
cmd("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 0.1)
sel = "@e[type=minecraft:vindicator,tag=dl_boss_tangmen_trial,limit=1]"
for i in range(120):
    p.stdin.write(f"execute in douluo:tangmen_realm run data get entity {sel} Health\n")
    if i % 20 == 0:
        p.stdin.write(f"execute in douluo:tangmen_realm run data get entity {sel} Pos\n")
        p.stdin.write("execute in douluo:boss_arena if entity @e[type=vindicator] run say VIND_IN_ARENA\n")
    p.stdin.flush(); time.sleep(0.15)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines))
print("deaths", sum(1 for l in lines if "DLDBG]" in l))
for l in lines[n0:]:
    if l.startswith(">>>") or "DLDBG]" in l or "Executed 18" in l or "ARENA_STILL" in l or "VIND_IN_ARENA" in l or "Killed" in l or "No entity" in l:
        print(l[:150])