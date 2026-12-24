# -*- coding: utf-8 -*-
import io
base = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions"
def patch(rel, pairs):
    p = base + "\\" + rel
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        if a not in s:
            print("MISS", rel, a[:30]); continue
        s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
    print("ok", rel)

patch(r"shalu\help.mcfunction", [
    ("【黑市】(-250,40,257) 常驻「黑市老板」，旁边的黑市伙计（-252,40,257）可用金魂币购买疗伤药、解毒药与魂骨碎片；血门守望者 (0,40,338) 出售唐晨挑战令。",
     "【黑市】(-250,40,257) 常驻「黑市老板」，旁边的黑市伙计（-252,40,257）可用金魂币购买疗伤药、解毒药与魂骨碎片。"),
])
patch(r"gameplay\help_cheats.mcfunction", [
    ("[③ 道具 · 魂环 · 魂骨 · 挑战令]", "[③ 道具 · 魂环 · 魂骨]"),
    ("货币/药剂/魂环/魂骨与 13 种 Boss 挑战令补领", "货币/药剂/魂环/魂骨补领"),
])
patch(r"gameplay\help_cheats\items.mcfunction", [
    ("===== 作弊指令 · 道具 · 魂环 · 魂骨 · 挑战令 =====", "===== 作弊指令 · 道具 · 魂环 · 魂骨 ====="),
    ("获得 金魂币 ×1：通用货币，可在商队/NPC 处购买挑战令、悬赏令、魂骨碎片等", "获得 金魂币 ×1：通用货币，可在商队/商城购买材料、悬赏令、魂骨碎片与魂导器等"),
    ("悬赏与合成的珍贵材料，可用于挑战令 / 魂骨打造", "悬赏与合成的珍贵材料，可用于魂骨匣、暗器与绝学锻造"),
])
