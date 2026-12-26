# -*- coding: utf-8 -*-
"""V1.4.0 天使 / 罗刹试炼全流程补测。"""
import re, subprocess, threading, time
from pathlib import Path
WP=Path(r"D:\Users\32088\桌面\mc\work_gameplay"); SRV=WP/"server_test"
JAVA=r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines=[]; failures=[]
def check(n,c,d=""):
    print(("PASS " if c else "FAIL ")+n+((" | "+str(d)[:200]) if d else ""),flush=True)
    if not c: failures.append(n)
p=subprocess.Popen([JAVA,"-Xms1G","-Xmx2G","-jar",str(SRV/"fabric-server-launch.jar"),"nogui"],cwd=str(SRV),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace",bufsize=1)
threading.Thread(target=lambda:[lines.append(l.rstrip("\n")) for l in p.stdout],daemon=True).start()
t0=time.time()
while time.time()-t0<240 and not any("Done (" in l for l in lines): time.sleep(0.5)
check("server_started",any("Done (" in l for l in lines),round(time.time()-t0,1)); time.sleep(8)
def send(c,w=0.35):
    i=len(lines); p.stdin.write(c+"\n"); p.stdin.flush(); time.sleep(w); return lines[i:]
def get(who,obj):
    s="\n".join(send(f"scoreboard players get {who} {obj}",0.25)); m=re.search(r"has (-?\d+)",s); return int(m.group(1)) if m else None
def setv(who,obj,v): send(f"scoreboard players set {who} {obj} {v}",0.12)
send("gamerule sendCommandFeedback true",0.2); send("scoreboard objectives add probe_obj dummy",0.15)
send("player mp3 spawn",2.5); time.sleep(0.8); send("gamemode survival mp3",0.2); send("effect give mp3 minecraft:resistance 9999 9",0.2)
send("execute in douluo:god_realm run forceload add -64 -74 64 58",0.8)
def reset():
    for t in ["dl_god","dl_god_angel","dl_god_rakshasa","dl_god_ring_pending","dl_gt_angel_boss_spawned","dl_gt_rakshasa_boss_spawned"]:
        send(f"tag mp3 remove {t}",0.08)
    for s in ["dl_god_done","dl_god_id","dl_god_trial","dl_god_trial_p"]: setv("mp3",s,0)
    setv("mp3","dl_awakened",1); setv("mp3","dl_power",90); setv("mp3","dl_rings",9); setv("mp3","dl_story",15)
def tpg(x,z,w=0.6): send(f"execute in douluo:god_realm run tp mp3 {x} -20 {z} 180 0",w)
def boss_count(tag):
    setv("#probe","probe_obj",0); send(f"execute in douluo:god_realm positioned 0 -20 0 as @e[type=minecraft:ravager,tag={tag}] run scoreboard players add #probe probe_obj 1",0.45); return get("#probe","probe_obj")
# 天使
reset(); send("tag mp3 add dl_boss_bi_dong_win",0.15)
send("execute as mp3 run function douluo:gameplay/god/trial_start_angel",0.8)
check("angel_started",get("mp3","dl_god_trial")==3,get("mp3","dl_god_trial"))
for x,z in [(48.5,-7.5),(56.5,-15.5),(48.5,-23.5),(40.5,-15.5)]: tpg(x,z,0.65)
check("angel_progress4",get("mp3","dl_god_trial_p")==4,get("mp3","dl_god_trial_p"))
check("angel_boss",boss_count("dl_gt_angel_boss")==1,boss_count("dl_gt_angel_boss"))
send("kill @e[type=minecraft:ravager,tag=dl_gt_angel_boss]",1.4)
check("angel_id3",get("mp3","dl_god_id")==3 and get("mp3","dl_god_done")==1,(get("mp3","dl_god_id"),get("mp3","dl_god_done")))
# 罗刹
reset(); send("tag mp3 add dl_boss_whale_win",0.15)
send("execute as mp3 run function douluo:gameplay/god/trial_start_rakshasa",0.8)
check("rakshasa_started",get("mp3","dl_god_trial")==4,get("mp3","dl_god_trial"))
for x,z in [(-29.5,32.5),(-39.5,42.5),(-19.5,42.5)]: tpg(x,z,0.65)
check("rakshasa_progress3",get("mp3","dl_god_trial_p")==3,get("mp3","dl_god_trial_p"))
check("rakshasa_boss",boss_count("dl_gt_rakshasa_boss")==1,boss_count("dl_gt_rakshasa_boss"))
send("kill @e[type=minecraft:ravager,tag=dl_gt_rakshasa_boss]",1.4)
check("rakshasa_id4",get("mp3","dl_god_id")==4 and get("mp3","dl_god_done")==1,(get("mp3","dl_god_id"),get("mp3","dl_god_done")))
errs=[]; idx=next((i for i,l in enumerate(lines) if "Done (" in l),0)
for l in lines[idx:]:
    if re.search(r"Failed to execute|Unknown or incomplete|Something went wrong|error:",l,re.I): errs.append(l)
check("no_runtime_errors",not errs,errs[:4])
send("execute in douluo:god_realm run forceload remove all",0.3); send("kill mp3",0.2); send("stop",2.0)
try: p.wait(timeout=30)
except Exception: p.kill()
(WP/"_probe_v140_gods2_out.txt").write_text("\n".join(lines),encoding="utf-8")
print("FAILURES:",failures if failures else "NONE")