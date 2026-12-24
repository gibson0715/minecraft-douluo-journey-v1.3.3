# -*- coding: utf-8 -*-
import re, subprocess, threading, time
from pathlib import Path
SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="gbk", errors="replace", bufsize=1)
def rd():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=rd, daemon=True).start()
t0 = time.time()
while time.time() - t0 < 180 and not any("Done (" in l for l in lines):
    time.sleep(0.4)
time.sleep(2)
def send(c, w=0.12):
    i = len(lines); p.stdin.write(c + "\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
blocks = ["stone_bricks","mossy_stone_bricks","cracked_stone_bricks","andesite","tuff","polished_andesite","chiseled_stone_bricks","dark_oak_log","dirt","grass_block","stone","cobblestone","air","deepslate","bedrock","red_carpet"]
coords = [(0,-17,0),(-18,-10,-26),(-35,-13,-33),(32,-13,40)]
for (x,y,z) in coords:
    hits=[]
    for b in blocks:
        out = send(f"execute in douluo:tangmen_realm if block {x} {y} {z} minecraft:{b} run say HIT_{b}", 0.12)
        if any(("HIT_"+b) in l for l in out):
            hits.append(b)
    print("BLOCK", x,y,z, "=>", hits)
for tag in ["dl_story_dugu_garden","dl_story_tangmen_keeper","dl_tm_decor"]:
    out = send(f"execute in douluo:tangmen_realm run execute if entity @e[tag={tag}] run say ENT_{tag}", 0.2)
    print("ENTITY", tag, any(("ENT_"+tag) in l for l in out))
print("--- score")
for l in send("scoreboard players get #tm_built dl_tm_built", 0.3):
    if "score" in l or "has" in l: print(l)
p.stdin.write("stop\n"); p.stdin.flush(); time.sleep(2)
try: p.wait(timeout=8)
except Exception: p.kill()