# -*- coding: utf-8 -*-
from pathlib import Path
hr = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\shalu\hellroad")

entry = hr / "entry.mcfunction"
s = entry.read_text(encoding="utf-8")
s = s.replace(
    "# v132 地狱路试炼入口：踏上地狱路南端桥头（桥南端 x -12..12, y 26..50, z -260..-200）即触发\nexecute in douluo:slaughter_city as @a[tag=!dl_hr_active,tag=!dl_hellroad_clear,x=-12,y=26,z=-260,dx=24,dy=24,dz=60] run function douluo:gameplay/shalu/hellroad/start",
    "# v132 地狱路试炼入口：踏上地狱路南端桥头（桥南端 x -12..12, y 26..50, z -260..-200）即触发\n# 失败后须先离开触发区再重新踏入，避免站在原地被每秒重复拉入试炼\nexecute as @a[tag=dl_hr_need_leave] unless entity @s[x=-12,y=26,z=-260,dx=24,dy=24,dz=60] run tag @s remove dl_hr_need_leave\nexecute in douluo:slaughter_city as @a[tag=!dl_hr_active,tag=!dl_hellroad_clear,tag=!dl_hr_need_leave,x=-12,y=26,z=-260,dx=24,dy=24,dz=60] run function douluo:gameplay/shalu/hellroad/start",
)
entry.write_text(s, encoding="utf-8", newline="\n")

fail = hr / "fail.mcfunction"
s = fail.read_text(encoding="utf-8")
s = s.replace("tag @s remove dl_hr_active\n", "tag @s remove dl_hr_active\ntag @s add dl_hr_need_leave\n", 1)
fail.write_text(s, encoding="utf-8", newline="\n")

pr = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py")
s = pr.read_text(encoding="utf-8")
old = '''pos = cmd_out("execute in douluo:slaughter_city run data get entity %s Pos" % sel, 0.5)'''
assert old in s
old2 = '''check("hellroad_stage1_at_430", "-430" in pos, pos[:120])'''
new2 = '''pnums = [float(x) for x in re.findall(r"(-?[\\d.]+)d", pos)]
check("hellroad_stage1_at_430", len(pnums) >= 3 and abs(pnums[0] - 0.5) <= 1.5 and abs(pnums[1] - 40.0) <= 1.0 and abs(pnums[2] + 430.0) <= 1.5, pos[:120])'''
assert old2 in s
s = s.replace(old2, new2)
pr.write_text(s, encoding="utf-8", newline="\n")
print("entry/fail/probe updated")
