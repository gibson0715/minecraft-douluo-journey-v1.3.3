# -*- coding: utf-8 -*-
p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\build_mrpack_v132.py"
s = open(p, encoding="utf-8").read()
bad = '    assert "dl_hr_need_leave" not in z.read(base + "shalu/help.mcfunction").decode("utf-8") or True\n'
assert bad in s
s = s.replace(bad, '    assert "挑战令" not in z.read("overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/shalu/help.mcfunction").decode("utf-8")\n')
open(p, "w", encoding="utf-8").write(s)
print("builder script fixed")
