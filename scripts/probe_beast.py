# -*- coding: utf-8 -*-
"""专项探针：在安全地面坐标生成全部 16 种魂兽，验证骑乘模型与掉落。"""
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe_beast.log"
SPECIES = ["mandala_snake","man_face_spider","ghost_wolf","phoenix_tail_snake","earth_bear","ice_snow_fox",
           "amethyst_wing_lion","gale_wolf","icefield_scorpion","purple_thunder_eagle","dark_gold_bear",
           "crypt_spider_empress","polar_snow_ape","soul_eater_flower","golden_crocodile_king","xuanbing_snake_emperor"]

p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                     encoding="utf-8", errors="replace", bufsize=1)
lines = []
def reader():
    with open(LOG, "w", encoding="utf-8") as f:
        for line in p.stdout:
            lines.append(line.rstrip("\n")); f.write(line); f.flush()
threading.Thread(target=reader, daemon=True).start()
start = time.time()
while time.time() - start < 120 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", any("Done (" in l for l in lines), round(time.time()-start,1))

def send(cmd, wait=0.5):
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

send("kill @e[type=minecraft:item]", 0.4)
send("forceload add -32 -32 32 32", 1.0)
send('summon minecraft:armor_stand 0 100 0 {Tags:["probe_stand"],Invulnerable:1b,NoGravity:1b}', 0.5)
send("tp @e[type=minecraft:armor_stand,tag=probe_stand] 0 90 0", 0.6)
send("execute at @e[type=minecraft:armor_stand,tag=probe_stand,limit=1] run douluo_beast spawn ghost_wolf", 1.0)
send("execute if entity @e[tag=dl_soulbeast] run say BEAST_ALIVE_OK", 0.4)
send("execute as @e[tag=dl_soulbeast_model,limit=1] on vehicle if entity @s[tag=dl_soulbeast] run say RIDING_OK", 0.4)
send("data get entity @e[tag=dl_soulbeast,limit=1] Passengers", 0.4)
send("execute at @e[tag=probe_stand,limit=1] run data get entity @e[tag=dl_soulbeast,limit=1] Pos", 0.4)
send("execute as @e[tag=dl_soulbeast_model,limit=1] at @s run data get entity @s Pos", 0.4)
send("kill @e[tag=dl_soulbeast]", 1.2)
send("execute if entity @e[type=minecraft:item] run say BEAST_LOOT_OK", 0.4)
for key in SPECIES:
    send("douluo_beast clear", 0.3)
    send(f"execute at @e[type=minecraft:armor_stand,tag=probe_stand,limit=1] run douluo_beast spawn {key}", 0.5)
    send(f"execute if entity @e[tag=dl_beast_key_{key}] run say KEY_OK_{key}", 0.35)
send("douluo_beast clear", 0.4)
send("execute unless entity @e[tag=dl_soulbeast] run say ALL_CLEAR_OK", 0.4)
send("stop", 0.8)
try: p.wait(timeout=30)
except Exception: p.kill()
print("exit", p.returncode)
for l in lines:
    if any(k in l for k in ["_OK", "Passengers", "entity data", "ERROR", "Exception", "failed", "Failed", "No entity"]):
        print(l)