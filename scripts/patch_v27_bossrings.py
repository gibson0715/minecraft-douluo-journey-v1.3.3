# -*- coding: utf-8 -*-
"""v27 Boss 奖励魂环补年份/兽种（reward_*.mcfunction）：击杀 Boss 时 victory_* 会调用 reward_* 直接 give 魂环，
这些魂环之前不带 dl_year/dl_sp（靠 Java 兜底 100000 年、无属性）。这里写入 110000 年（万年 80000 for 唐三）
与对应 Boss 兽种 id，并把物品名改成“十万年魂环·XXX（110,000年）”。"""
import re
from pathlib import Path

BOSS = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\boss")
TBL = {
    "titan_ape": (17, "泰坦巨猿", 110000, "十万年魂环", 2105),
    "azure_bull_python": (18, "天青牛蟒", 110000, "十万年魂环", 2105),
    "ice_scorpion": (19, "冰碧帝皇蝎", 110000, "十万年魂环", 2105),
    "deep_sea_whale": (20, "深海魔鲸", 110000, "十万年魂环", 2105),
    "hu_lie_na": (21, "胡列娜", 110000, "十万年魂环", 2105),
    "xie_yue": (22, "邪月", 110000, "十万年魂环", 2105),
    "yan": (23, "焱", 110000, "十万年魂环", 2105),
    "gu_rong": (24, "骨斗罗·古榕", 110000, "十万年魂环", 2105),
    "tang_hao": (25, "昊天斗罗·唐昊", 110000, "十万年魂环", 2105),
    "bo_sai_xi": (26, "海神斗罗·波塞西", 110000, "十万年魂环", 2105),
    "tang_chen": (27, "修罗斗罗·唐晨", 110000, "十万年魂环", 2105),
    "tang_san": (28, "海神·唐三", 80000, "万年魂环", 2104),
    "bi_dong": (29, "教皇·比比东", 110000, "十万年魂环", 2105),
}

for key, (sp, name_cn, year, tier_cn, cmd) in TBL.items():
    p = BOSS / f"reward_{key}.mcfunction"
    if not p.exists():
        print("MISSING", p)
        continue
    txt = p.read_text(encoding="utf-8")
    lines = txt.split("\n")
    changed = False
    for i, ln in enumerate(lines):
        if "minecraft:snowball" in ln and f"CustomModelData:{cmd}," in ln:
            if "dl_year" in ln:
                continue
            new = ln.replace(f"CustomModelData:{cmd},", f"CustomModelData:{cmd},dl_year:{year},dl_sp:{sp},", 1)
            new = new.replace(f'"text":"{tier_cn}"', f'"text":"{tier_cn}·{name_cn}（{year:,}年）"', 1)
            lines[i] = new
            changed = True
    if changed:
        p.write_text("\n".join(lines), encoding="utf-8")
        print("patched", key, sp, year)
    else:
        print("no-ring-line or already", key)