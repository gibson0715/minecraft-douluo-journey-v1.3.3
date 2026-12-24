# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v131_mech.py")
s = p.read_text(encoding="utf-8")
reps = [
('def cmd_out(cmd, wait=0.6):',
 'def send_batch(cmds, wait=1.2):\n    for c in cmds:\n        p.stdin.write(c + "\\n")\n    p.stdin.flush()\n    time.sleep(wait)\n\n\ndef cmd_out(cmd, wait=0.6):'),
('execute in douluo:boss_arena positioned 0.5 26 0.5 run function douluo:gameplay/boss/spawn_tang_hao',
 'execute in douluo:boss_arena positioned 0.5 26 14.5 run function douluo:gameplay/boss/spawn_tang_hao'),
('send("execute in douluo:boss_arena as mp1 run function douluo:gameplay/tangmen/start_trial", 1.2)\nsend("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.5)',
 'send("execute in douluo:tangmen_realm run tp mp1 -45.5 -16 -56.5 90 0", 0.6)\nsend("execute in douluo:tangmen_realm run tp mp2 -40.5 -16 -56.5 90 0", 0.6)\nsend_batch(["scoreboard players set mp1 dl_tm_fight 1", "execute in douluo:tangmen_realm positioned -56 -16 -56 run function douluo:gameplay/tangmen/spawn_trial_boss"], 1.4)'),
('send("tag mp1 remove dl_in_arena", 0.2)\nsend("tag mp2 remove dl_in_arena", 0.2)\n', ''),
]
for a, b in reps:
    if a not in s:
        print("MISS:", a[:80])
        continue
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("patched3")