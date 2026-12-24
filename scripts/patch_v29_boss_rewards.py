# -*- coding: utf-8 -*-
"""v29 修复 Boss 奖励魂环（不重跑 gen_datapack，避免覆盖 v27 魂环吸收补丁）：
- 泰坦巨猿 / 天青牛蟒：万年黑环(2104, 万年魂环) → 十万年红环(2105, 十万年魂环·XXX（110,000年）)
- 全部 9 位发环 Boss 的奖励环写入 dl_year / dl_sp（与 RingMeta.SP_CN 17..29 对应），
  让 Boss 魂环带属性、带年份强度，不再是无属性通用环。
"""
import re
from pathlib import Path

BOSS = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\boss")
# key -> (tier, cmd, color, sp, 兽种名, year)
TBL = {
    "titan_ape": (5, 2105, "red", 17, "泰坦巨猿", 110000),
    "azure_bull_python": (5, 2105, "red", 18, "天青牛蟒", 110000),
    "ice_scorpion": (5, 2105, "red", 19, "冰碧帝皇蝎", 110000),
    "deep_sea_whale": (5, 2105, "red", 20, "深海魔鲸", 110000),
    "tang_hao": (5, 2105, "red", 25, "昊天斗罗·唐昊", 110000),
    "bo_sai_xi": (5, 2105, "red", 26, "海神斗罗·波塞西", 110000),
    "tang_chen": (5, 2105, "red", 27, "修罗斗罗·唐晨", 110000),
    "tang_san": (4, 2104, "dark_purple", 28, "海神·唐三", 80000),
    "bi_dong": (5, 2105, "red", 29, "教皇·比比东", 110000),
}
TIER_CN = {4: "万年", 5: "十万年"}

for key, (tier, cmd, color, sp, spn, year) in TBL.items():
    p = BOSS / f"reward_{key}.mcfunction"
    if not p.exists():
        print("MISSING", p)
        continue
    lines = p.read_text(encoding="utf-8").split("\n")
    hit = False
    for i, ln in enumerate(lines):
        if "minecraft:snowball" not in ln:
            continue
        m = re.search(r"CustomModelData:(\d+)", ln)
        if not m or not (2101 <= int(m.group(1)) <= 2105):
            continue
        # 重建该 give 行（保留末尾数量）
        cnt = ln.rsplit("}", 1)[-1].strip() or "1"
        name = f"{TIER_CN[tier]}魂环·{spn}（{year:,}年）"
        lore = [f"魂环年份：{year:,} 年（{TIER_CN[tier]}）",
                "右键吸收 · 自动占据下一魂环位",
                "需魂力达到：下一环位 × 10"]
        disp = "Name:'{\"text\":\"" + name + "\",\"italic\":false,\"color\":\"" + color + "\"}',Lore:[" + \
               ",".join("'{\"text\":\"" + x + "\",\"italic\":false,\"color\":\"gray\"}'" for x in lore) + "]"
        lines[i] = ("give @s minecraft:snowball{CustomModelData:%d,dl_year:%d,dl_sp:%d,display:{%s}} %s"
                    % (cmd, year, sp, disp, cnt))
        hit = True
        break
    if not hit:
        print("NO RING LINE", key)
        continue
    p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("patched", key, "->", cmd, year, sp, spn)
print("DONE")