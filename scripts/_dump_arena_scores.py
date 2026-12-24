# -*- coding: utf-8 -*-
from pathlib import Path
import nbtlib
p = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆\data\scoreboard.dat")
f = nbtlib.load(str(p))
print("top keys:", list(f.keys()))
data = f["data"]
print("data keys:", list(data.keys()))
# player scores
ps = data.get("PlayerScores", [])
print("num scores:", len(ps))
tmp = {}
for s in ps:
    obj = str(s.get("Objective",""))
    name = str(s.get("Name",""))
    val = int(s.get("Score",0))
    if obj in ("dl_arena_busy","dl_arena_stage","dl_arena_timer","dl_arena_retry","dl_arena_boss"):
        tmp.setdefault(obj, []).append((name,val))
for k in ("dl_arena_busy","dl_arena_stage","dl_arena_timer","dl_arena_retry","dl_arena_boss"):
    print(k, tmp.get(k))
# objectives list
print("objectives:", [str(o.get("Name")) for o in data.get("Objectives", [])][:60])
