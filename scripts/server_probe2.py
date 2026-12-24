# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
LOG = SRV / "probe2_out.log"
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
while time.time() - start < 90 and not any("Done (" in l for l in lines):
    time.sleep(0.5)
print("started", any("Done (" in l for l in lines))

def send(cmd, wait=0.6):
    p.stdin.write(cmd + "\n"); p.stdin.flush(); time.sleep(wait)

cmds = [
    "kill @e[type=!minecraft:player]",
    "summon minecraft:ravager 0 -59 4 {Tags:[\"testrav\"]}",
    "execute if entity @e[tag=testrav] run say RAV_OK",
    "execute if entity @e[type=minecraft:ravager] run say RAV_TYPE_OK",
    "summon minecraft:ravager 0 -59 6 {Tags:[\"dl_boss\",\"dl_boss_titan_ape\"],CustomName:'{\"text\":\"测试\",\"color\":\"gold\",\"bold\":true}',CustomNameVisible:1b,Attributes:[{Name:\"minecraft:generic.max_health\",Base:340.0d}],Health:340.0f}",
    "execute if entity @e[tag=dl_boss_titan_ape] run say RAV_NBT_OK",
    "data get entity @e[tag=testrav,limit=1] Tags",
    "summon minecraft:item_display 0 -59 4 {Tags:[\"testdisp\"],item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:4001}}}",
    "execute if entity @e[tag=testdisp] run say DISP_LOWER_OK",
    "summon minecraft:item_display 0 -59 4 {Tags:[\"testdisp2\"],Item:{id:\"minecraft:amethyst_shard\",Count:1b,tag:{CustomModelData:4001}}}",
    "execute if entity @e[tag=testdisp2] run say DISP_UPPER_OK",
    "summon minecraft:marker 0 -59 0 {Tags:[\"probe\"]}",
    "execute as @e[type=minecraft:marker,tag=probe,limit=1] at @s positioned ^ ^ ^4 run summon minecraft:ravager ~ ~ ~ {Tags:[\"posrav\"]}",
    "execute if entity @e[tag=posrav] run say POSRAV_OK",
    "execute as @e[type=minecraft:marker,tag=probe,limit=1] at @s run tp @e[type=minecraft:marker,tag=probe,limit=1] ~ ~ ~",
    "stop",
]
for c in cmds:
    send(c)
try:
    p.wait(timeout=30)
except Exception:
    p.kill()