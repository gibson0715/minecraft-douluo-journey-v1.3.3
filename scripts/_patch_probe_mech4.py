# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v131_mech.py")
s = p.read_text(encoding="utf-8")
reps = [
('send("execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0", 0.5)\ntime.sleep(1.2)',
 'send("execute in douluo:boss_arena run tp mp2 0.5 26 -8.5 0 0", 0.5)\ntime.sleep(5.0)'),
('send("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\nsend_batch(',
 'send("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\ntime.sleep(4.5)\nsend_batch('),
]
for a, b in reps:
    if a not in s:
        print("MISS:", a[:80])
        continue
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched4")