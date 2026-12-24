# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world\datapacks\douluo_gameplay\data\douluo\functions")
def fpath(name):
    # name like douluo:gameplay/tick
    n = name.split(":")[1]
    return ROOT / (n + ".mcfunction")
seen = set()
kills = []
def visit(name):
    if name in seen: return
    seen.add(name)
    fp = fpath(name)
    if not fp.exists():
        return
    for line in fp.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("#"): continue
        if " kill " in s or s.startswith("kill "):
            kills.append((name, s[:160]))
        for m in re.finditer(r'function\s+(douluo:[a-z0-9_/\.]+)', s):
            visit(m.group(1))
visit("douluo:gameplay/tick")
print("reachable functions:", len(seen))
print("kill lines reachable:", len(kills))
for n, k in kills:
    print(n, "::", k)