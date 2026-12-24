# -*- coding: utf-8 -*-
import os
TANGMEN = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\tangmen"
p = os.path.join(TANGMEN, "talk_keeper.mcfunction")
s = open(p, encoding="utf-8").read()
a = "击败守关机关傀『墨问』，胜者可得唐门绝学与魂骨匣。"
assert a in s
s = s.replace(a, "击败守关机关傀『墨问』（推荐战力 2500），胜者可得唐门绝学与魂骨匣。")
s = s.replace('"contents":{"text":"传送至唐门试炼场，挑战 19500 血守关 Boss"', '"contents":{"text":"传送至唐门试炼场，挑战 19500 血守关 Boss（推荐战力 2500）"')
open(p, "w", encoding="utf-8", newline="\n").write(s)

p = os.path.join(TANGMEN, "talk_dugu.mcfunction")
s = open(p, encoding="utf-8").read()
a = "“只是最近泉眼北侧盘着一条冰火毒蛟，把药圃糟蹋得不成样子。你若能除掉它，药园便向你开放。”"
assert a in s
s = s.replace(a, "“只是最近泉眼北侧盘着一条冰火毒蛟（推荐战力 3300），把药圃糟蹋得不成样子。你若能除掉它，药园便向你开放。”")
s = s.replace('"contents":{"text":"传送至药园战斗位，挑战 24650 血守护兽"', '"contents":{"text":"传送至药园战斗位，挑战 24650 血守护兽（推荐战力 3300）"')
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("tangmen ok")

import glob
for f in sorted(glob.glob(r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters\*.snbt")):
    s = open(f, encoding="utf-8").read()
    print(os.path.basename(f), len(s), "lines", s.count("\n"), "quests", s.count("type:"))
