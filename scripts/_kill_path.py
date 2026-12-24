# -*- coding: utf-8 -*-
import re
from pathlib import Path
from collections import deque
ROOT = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world\datapacks\douluo_gameplay\data\douluo\functions")
def fpath(name):
    n = name.split(":")[1]
    return ROOT / (n + ".mcfunction")
edges = {}
def children(name):
    if name in edges: return edges[name]
    out = []
    fp = fpath(name)
    if fp.exists():
        for line in fp.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("#"): continue
            for m in re.finditer(r'function\s+(douluo:[a-z0-9_/\.]+)', s):
                out.append((m.group(1), s[:170]))
    edges[name] = out
    return out
def path_to(target):
    q = deque([("douluo:gameplay/tick", [("douluo:gameplay/tick", "START")])])
    seen = {"douluo:gameplay/tick"}
    while q:
        cur, path = q.popleft()
        if cur == target:
            return path
        for ch, line in children(cur):
            if ch in seen: continue
            seen.add(ch)
            q.append((ch, path + [(ch, line)]))
    return None
for t in ["douluo:gameplay/tangmen/cheat_trial_win", "douluo:gameplay/tangmen/start_trial"]:
    p = path_to(t)
    print("==== path to", t)
    if p:
        for n, line in p:
            print("  ", n, " <= ", line)
    else:
        print("  unreachable")