import subprocess, threading, time, re
SRV = r"D:\Users\32088\桌面\mc\work_gameplay\server_test"
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=SRV, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)
lines = []
def rd():
    for l in p.stdout:
        lines.append(l.rstrip("\n"))
threading.Thread(target=rd, daemon=True).start()
t0=time.time()
while time.time()-t0<240 and not any("Done (" in l for l in lines): time.sleep(0.5)
time.sleep(8)
def send(c, w=0.6):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
print("started", round(time.time()-t0,1))
send("player mp1 spawn", 2.5); time.sleep(1)
send("gamemode survival mp1"); send("effect give mp1 minecraft:resistance 9999 4", 0.4)
send("execute in douluo:slaughter_city run tp mp1 0.5 40 -220 0 0", 0.6)
time.sleep(1.2)
for l in send('data get entity mp1 Tags', 0.6): print("TAGS>", l[-200:]) if "Server thread" in l else None
for l in send('execute in douluo:slaughter_city run say @@DIMOK', 0.5): print("DIM>", l[-160:]) if "Server thread" in l else None
for l in send('execute in douluo:slaughter_city as @a[x=-8,y=38,z=-250,dx=16,dy=8,dz=44] run say @@SELMATCH', 0.6): print("SEL>", l[-160:]) if "Server thread" in l else None
for l in send('execute in douluo:slaughter_city run data get entity mp1 Pos', 0.6): print("POS>", l[-160:]) if "Server thread" in l else None
for l in send('function douluo:gameplay/shalu/hellroad/entry', 1.0): print("ENTRY>", l[-200:]) if "Server thread" in l else None
for l in send('data get entity mp1 Tags', 0.6): print("TAGS2>", l[-220:]) if "Server thread" in l else None
for l in send('scoreboard players get mp1 dl_hr_timer', 0.5): print("TMR>", l[-100:])
for l in send('execute in douluo:slaughter_city run attribute @e[type=minecraft:husk,tag=dl_hr_s1,limit=1] minecraft:generic.max_health get', 0.6): print("HP>", l[-160:])
send("stop", 1.0)
try: p.wait(timeout=25)
except Exception: p.kill()
