# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\_dbg_tm12_out.txt")
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout: lines.append(l.rstrip())
threading.Thread(target=rd, daemon=True).start()
t = time.time()
while time.time() - t < 240 and not any("Done (" in l for l in lines): time.sleep(.5)
time.sleep(10)
def cmd(c, w=0.35):
    lines.append(">>> " + c)
    p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w)
cmd("player mp1 spawn", 3.0)
cmd("gamemode survival mp1", .3)
cmd("effect give mp1 minecraft:resistance 9999 4", .3)
cmd("scoreboard players set mp1 dl_power 99", .2)
cmd("execute in douluo:tangmen_realm run tp mp1 -40.5 -16 -56.5 90 0", .5)
time.sleep(8.0)
# 1) boss_arena 里现有 vindicator 的详情
cmd("execute in douluo:boss_arena run data get entity @e[type=vindicator,limit=1] Pos")
cmd("execute in douluo:boss_arena run data get entity @e[type=vindicator,limit=1] Tags")
cmd("execute in douluo:boss_arena run data get entity @e[type=vindicator,limit=1] Health")
cmd("execute in douluo:boss_arena run data get entity @e[type=vindicator,limit=1] CustomName")
# 2) 统计各维度 vindicator 数量
cmd("execute in douluo:boss_arena run execute if entity @e[type=vindicator] run say ARENA_VIND_YES")
cmd("execute in douluo:tangmen_realm run execute if entity @e[type=vindicator] run say TM_VIND_YES")
cmd("execute in minecraft:overworld run execute if entity @e[type=vindicator] run say OW_VIND_YES")
cmd("execute in douluo:tangmen_realm run kill @e[type=vindicator]", 0.3)
cmd("execute in douluo:tangmen_realm run kill @e[type=vindicator]", 0.3)
cmd("execute as @a[name=mp1] at @s run function douluo:gameplay/tangmen/start_trial", 0.1)
for i in range(110):
    p.stdin.write("execute in douluo:tangmen_realm run data get entity @e[type=vindicator,tag=dl_boss_tangmen_trial,limit=1] Health\n")
    if i % 20 == 0:
        p.stdin.write("execute in douluo:boss_arena run data get entity @e[type=vindicator,limit=1] Pos\n")
    p.stdin.flush(); time.sleep(0.15)
cmd("stop", .5)
try: p.wait(timeout=15)
except Exception: p.kill()
LOG.write_text("\n".join(lines), encoding="utf-8")
print("dumped", len(lines), "deaths", sum(1 for l in lines if "DLDBG]" in l))
for idx, l in enumerate(lines):
    if l.startswith(">>>") or "DLDBG]" in l or "entity data" in l or "Executed 18" in l or "VIND_YES" in l:
        print(l[:160])