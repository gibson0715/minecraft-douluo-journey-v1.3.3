# -*- coding: utf-8 -*-
import nbtlib
from pathlib import Path

SAVE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
f = nbtlib.load(SAVE / "data" / "scoreboard.dat")
d = f["data"]
print("keys:", list(d.keys()))
players = d.get("Players", [])
for p in players:
    name = str(p.get("Name", p.get("Id", "")))
    if name in ("#arena",) or "jianjian" in name or "arena" in name:
        print("== players entry:", name[:80])
        print("   scores:", {k: int(v) for k, v in p.get("Scores", {}).items() if "arena" in str(k)} if name == "#arena" else None)
        print("   all scores count:", len(p.get("Scores", {})))
        print("   tags:", [str(t) for t in p.get("Tags", [])])

# #arena has 0 scores? dump all entries with dl_arena in scores
for p in players:
    sc = p.get("Scores", {})
    ks = [str(k) for k in sc.keys() if "dl_arena" in str(k)]
    if ks:
        print("ENTRY", str(p.get("Id", ""))[:40], str(p.get("Name", ""))[:30], {k: int(sc[k]) for k in ks})

for p in players:
    nm = str(p.get("Name", ""))
    if "jianjian" in nm:
        sc = {str(k): int(v) for k, v in p.get("Scores", {}).items()}
        print("player scores:", sc)
        print("player tags:", [str(t) for t in p.get("Tags", [])])