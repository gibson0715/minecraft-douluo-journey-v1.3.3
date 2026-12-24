# -*- coding: utf-8 -*-
import os, re
HR = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\shalu\hellroad"

p = os.path.join(HR, "tick.mcfunction")
s = open(p, encoding="utf-8").read()
s = s.replace("execute as @a[tag=dl_hr_active,scores={dl_hr_stage=1}] if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s1] run function douluo:gameplay/shalu/hellroad/stage1_clear",
              "execute in douluo:slaughter_city as @a[tag=dl_hr_active,scores={dl_hr_stage=1}] at @s if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s1] run function douluo:gameplay/shalu/hellroad/stage1_clear")
s = s.replace("execute as @a[tag=dl_hr_active,scores={dl_hr_stage=2}] if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s2] run function douluo:gameplay/shalu/hellroad/stage2_clear",
              "execute in douluo:slaughter_city as @a[tag=dl_hr_active,scores={dl_hr_stage=2}] at @s if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s2] run function douluo:gameplay/shalu/hellroad/stage2_clear")
s = s.replace("execute as @a[tag=dl_hr_active,scores={dl_hr_stage=3}] if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s3] run function douluo:gameplay/shalu/hellroad/stage3_clear",
              "execute in douluo:slaughter_city as @a[tag=dl_hr_active,scores={dl_hr_stage=3}] at @s if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s3] run function douluo:gameplay/shalu/hellroad/stage3_clear")
open(p, "w", encoding="utf-8", newline="\n").write(s)

p = os.path.join(HR, "stage1_clear.mcfunction")
s = open(p, encoding="utf-8").read()
s = s.replace("execute store result score #hr_show dl_tmp run scoreboard players get @s dl_hr_timer\n", "")
open(p, "w", encoding="utf-8", newline="\n").write(s)

# 战力：13 个 talk 文件 + 唐门 keeper/dugu
STORY = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\story"
TANGMEN = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\tangmen"
POW = {
    "hu_lie_na": 900, "xie_yue": 950, "yan": 1200, "tang_san": 1500,
    "gu_rong": 3200, "tang_hao": 5000, "bo_sai_xi": 7800, "bi_dong": 9000,
    "ice_scorpion": 11000, "azure_bull_python": 11500, "titan_ape": 12000,
    "tang_chen": 12500, "deep_sea_whale": 15000,
}
for name, pv in POW.items():
    p = os.path.join(STORY, "talk_%s.mcfunction" % name)
    s = open(p, encoding="utf-8").read()
    if "推荐战力" in s:
        print("skip", name); continue
    # 第3行：“挑战信息：… ｜ 推荐魂力 Lv.XX ｜ 奖励…”
    m = re.search(r"推荐魂力 (Lv\.[0-9]+)", s)
    assert m, name
    s = s.replace("推荐魂力 %s ｜" % m.group(1), "推荐魂力 %s ｜ 推荐战力 %d ｜" % (m.group(1), pv), 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("ok", name, pv)

for fn, kw, pv in [("talk_keeper.mcfunction", "墨问", 2500), ("talk_dugu.mcfunction", "冰火毒蛟", 3300)]:
    p = os.path.join(TANGMEN, fn)
    if os.path.exists(p):
        print(fn, "exists, contains 战力?", "战力" in open(p, encoding="utf-8").read())
    else:
        print("missing", p)
