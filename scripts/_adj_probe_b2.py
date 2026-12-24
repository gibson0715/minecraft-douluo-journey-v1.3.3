from pathlib import Path
import re
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v133_batch2.py")
t = p.read_text(encoding="utf-8")
t = t.replace('send("execute in douluo:slaughter_city run tp mp2 100 40 101 0 0", 0.5)', 'send("tp mp2 100 40 101 0 0", 0.5)')
t = t.replace('send("execute in douluo:slaughter_city run tp mp1 100 40 100 0 0", 0.4)', 'send("tp mp1 100 40 100 0 0", 0.4)')
t = t.replace('send("execute in douluo:slaughter_city positioned 100 40 100 run function douluo:gameplay/boss/spawn_xie_yue", 1.0)', 'send("execute at mp1 positioned 100 40 100 run function douluo:gameplay/boss/spawn_xie_yue", 1.0)')
p.write_text(t, encoding="utf-8")
print("patched2")
