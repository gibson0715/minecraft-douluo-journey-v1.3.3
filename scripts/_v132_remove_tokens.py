# -*- coding: utf-8 -*-
import os, re, glob

FUN = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay"

# 1) delete token files
removed = []
for pat in ["items/rc_boss_token.mcfunction", "boss/use_*.mcfunction", "items/refund/bt_*.mcfunction"]:
    for p in glob.glob(os.path.join(FUN, pat)):
        os.remove(p); removed.append(os.path.basename(p))
print("deleted files:", len(removed))

# 2) right_click line 20
p = os.path.join(FUN, "items", "right_click.mcfunction")
lines = open(p, encoding="utf-8").read().splitlines(True)
new = [l for l in lines if "rc_boss_token" not in l]
open(p, "w", encoding="utf-8", newline="").writelines(new)
print("right_click lines", len(lines), "->", len(new))

# 3) help.mcfunction texts
p = os.path.join(FUN, "help.mcfunction")
s = open(p, encoding="utf-8").read()
old8 = "⑧ Boss 挑战：在各地势力 NPC 处用金魂币购买「Boss 挑战令」，前往对应地点右键使用；Boss 可重复挑战，80 格内参与者各自获得奖励。"
new8 = "⑧ Boss 挑战：与各地势力 NPC 对话后点击「发起挑战」即可进入独立 Boss 战场（NPC 会告知推荐魂力、推荐战力与奖励）；Boss 可重复挑战，附近 16 格队友会同进，80 格内参与者各自获得奖励。"
old12 = "⑫ 史莱克学院（索托城东侧）可向弗兰德院长购买「唐三挑战令」；击败唐三后永久习得玄天功，修炼速度加快。"
new12 = "⑫ 史莱克学院（索托城东侧）可找唐三发起挑战；击败唐三后永久习得玄天功，修炼速度加快。"
old17 = "道具与挑战令、13 位 Boss"
new17 = "道具与魂骨、13 位 Boss"
old30 = "旧版各城村民商人（悬赏令、挑战令、药剂等）右键点击也会自动打开同一商城的「旧城兑换」页。"
new30 = "旧版各城村民商人（悬赏令、药剂等）右键点击也会自动打开同一商城的「旧城兑换」页。"
for a, b in [(old8, new8), (old12, new12), (old17, new17), (old30, new30)]:
    assert a in s, a
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("help.mcfunction updated")

# 4) help_cheats/items.mcfunction: drop section 四 (tokens)
p = os.path.join(FUN, "help_cheats", "items.mcfunction")
lines = open(p, encoding="utf-8").read().splitlines(True)
new = [l for l in lines if "refund/bt_" not in l and "Boss 挑战令（13 种" not in l]
open(p, "w", encoding="utf-8", newline="").writelines(new)
print("help_cheats/items lines", len(lines), "->", len(new))

# 5) boss1/boss2 wording
for fn in ["boss1.mcfunction", "boss2.mcfunction"]:
    p = os.path.join(FUN, "help_cheats", fn)
    s = open(p, encoding="utf-8").read()
    n = s.count("绕过等级 / 地点 / 挑战令")
    s = s.replace("绕过等级 / 地点 / 挑战令", "绕过等级 / 地点 / 前置门槛")
    open(p, "w", encoding="utf-8").write(s)
    print(fn, "replaced", n)

# 6) talk_shalu_guide / talk_shalu_broker
p = os.path.join(FUN, "story", "talk_shalu_guide.mcfunction")
s = open(p, encoding="utf-8").read()
s = s.replace("1. 入口广场在 (0,40,338)，血门守望者就在旁边卖挑战令与补给；", "1. 入口广场在 (0,40,338)，血衣就在旁边指引，广场可领补给；")
open(p, "w", encoding="utf-8").write(s)

p = os.path.join(FUN, "story", "talk_shalu_broker.mcfunction")
s = open(p, encoding="utf-8").read()
s = s.replace("“嘿嘿，只要金魂币够，疗伤药、解毒剂、挑战令，我这儿都有。”", "“嘿嘿，只要金魂币够，疗伤药、解毒剂、魂骨碎片，我这儿都有。”")
s = s.replace("黑市伙计就在旁边（-252,40,257），右键他即可用金魂币交易疗伤药、解毒药与魂骨碎片；血门守望者（0,40,338）出售唐晨挑战令。", "黑市伙计就在旁边（-252,40,257），右键他即可用金魂币交易疗伤药、解毒药与魂骨碎片。")
open(p, "w", encoding="utf-8").write(s)
print("story updated")

# 7) world_npcs: strip token recipes from villager Offers
p = os.path.join(FUN, "setup", "world_npcs.mcfunction")
s = open(p, encoding="utf-8").read()
out = []
i = 0
removed_recipes = 0
key = "Offers:{Recipes:["
while True:
    j = s.find(key, i)
    if j < 0:
        out.append(s[i:]); break
    out.append(s[i:j + len(key)])
    k = j + len(key)
    # parse recipe blocks at depth
    depth = 0
    start = k
    recipes = []
    cur = None
    while k < len(s):
        c = s[k]
        if c == "{":
            if depth == 0: cur_start = k
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                recipes.append(s[cur_start:k + 1])
                if k + 1 < len(s) and s[k + 1] == ",":
                    k += 1
                elif k + 1 < len(s) and s[k + 1] == "]":
                    pass
        elif c == "]" and depth == 0:
            break
        k += 1
    kept = [r for r in recipes if not re.search(r"CustomModelData:22(3[1-9]|4[0-3])\b", r)]
    removed_recipes += len(recipes) - len(kept)
    out.append(",".join(kept))
    out.append("]")
    i = k + 1
s2 = "".join(out)
open(p, "w", encoding="utf-8").write(s2)
print("world_npcs removed recipes:", removed_recipes, "remaining token refs:", len(re.findall(r"CustomModelData:22(?:3[1-9]|4[0-3])\b", s2)))
