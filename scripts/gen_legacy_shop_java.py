# -*- coding: utf-8 -*-
"""从 world_npcs.mcfunction 的旧版村民 Offers 中提取金魂币交易，生成 ShopLegacyData.java。
用括号配平提取 sell:{...} 完整物品 NBT，保证与数据包发放的物品逐字节一致。"""
import json
import re
from pathlib import Path

SRC = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\setup\world_npcs.mcfunction")
OUT = Path(r"D:\Users\32088\桌面\mc\work_uimod\src\main\java\com\douluo\ui\ShopLegacyData.java")


def balanced(text, start):
    """text[start] == '{'；返回包含匹配右括号的完整子串。"""
    assert text[start] == "{"
    depth = 0
    in_sq = False
    in_dq = False
    esc = False
    for i in range(start, len(text)):
        c = text[i]
        if in_sq:
            if c == "'":
                in_sq = False
            continue
        if in_dq:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_dq = False
            continue
        if c == "'":
            in_sq = True
        elif c == '"':
            in_dq = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise ValueError("unbalanced")


seen = {}
total_recipes = 0
for line in SRC.read_text(encoding="utf-8").splitlines():
    if "CustomModelData:2201" not in line:
        continue
    pos = 0
    while True:
        bi = line.find("buy:{", pos)
        if bi < 0:
            break
        buy = balanced(line, bi + 4)
        si = line.find("sell:{", bi)
        sell = balanced(line, si + 5)
        pos = si + 6
        total_recipes += 1
        if "CustomModelData:2201" not in buy:
            print("NON-GOLD BUY skipped:", buy[:120])
            continue
        bcnt = int(re.search(r"Count:(\d+)b", buy).group(1))
        scnt = int(re.search(r"Count:(\d+)b", sell).group(1))
        scmd = re.search(r"CustomModelData:(\d+)", sell)
        if not scmd:
            print("NO CMD sell skipped:", sell[:120])
            continue
        cmd = int(scmd.group(1))
        if cmd in (2213, 2217, 2218):
            continue
        name_m = re.search(r"Name:'(\{.*?\})'", sell)
        name = json.loads(name_m.group(1))["text"] if name_m else "物品"
        key = cmd
        # 同一物品多个 NPC 售卖：取最低价；同价取每份件数更多的
        cand = (bcnt, -scnt)
        if key not in seen or cand < (seen[key][0], -seen[key][4]):
            seen[key] = (bcnt, name, cmd, sell, scnt)

DESC = {
    2210: "武魂觉醒石：可重新觉醒武魂。旧城商队保留兑换。",
    2211: "魂师徽章：魂师身份的信物。",
    2214: "魂力药剂：饮用后回复魂力。",
    2215: "疗伤药：快速回复生命。",
    2216: "解毒剂：解除中毒状态。",
    2219: "唐门·诸葛神弩箭匣：右键连发，唐门基础暗器。",
    2220: "仙草·绮罗郁金香：首次炼化永久提升最大生命。",
    2221: "悬赏令：可在悬赏处接取悬赏任务。",
}
for c in range(2231, 2243):
    DESC[c] = "Boss 挑战令：在对应地点右键使用，进入 Boss 挑战。"


def jesc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')


lines = [
    "package com.douluo.ui;",
    "",
    "import java.util.ArrayList;",
    "import java.util.Collections;",
    "import java.util.List;",
    "",
    "/**",
    " * V1.3.0 旧城商队兑换数据：把旧版 16 位村民商人的金魂币交易（挑战令、药剂、悬赏令等）",
    " * 原样迁入新商城（金币栏扣款）。出售物品使用原版村民 Offers 的完整 NBT，保证与数据包物品一致。",
    " * 注：旧「魂导器·储物戒」下架（魂导器统一由魂导器阁出售）；魂环结晶/魂骨碎片只在万宝商会材料商城出售。",
    " */",
    "public final class ShopLegacyData {",
    "    private ShopLegacyData() {}",
    "",
    "    public record Entry(String name, String desc, int price, String snbt, int count) {}",
    "",
    "    private static final List<Entry> ENTRIES = new ArrayList<>();",
    "",
    "    private static void add(String name, String desc, int price, String snbt, int count) {",
    "        ENTRIES.add(new Entry(name, desc, price, snbt, count));",
    "    }",
    "",
    "    static {",
]
for key in sorted(seen):
    price, name, cmd, sell, scnt = seen[key]
    d = DESC.get(key, "旧城商队兑换物品。") + (f"（每份 {scnt} 件）" if scnt > 1 else "")
    lines.append(f'        add("{jesc(name)}", "{jesc(d)}", {price}, "{jesc(sell)}", {scnt});')
lines += [
    "    }",
    "",
    "    public static List<Entry> all() {",
    "        return Collections.unmodifiableList(ENTRIES);",
    "    }",
    "}",
]
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")

# 自检：括号配平 + 关键 NBT 结构
for key, (price, name, cmd, sell, scnt) in seen.items():
    assert sell.count("{") == sell.count("}"), (key, name)
    assert sell.startswith('{id:"minecraft:snowball",Count:') and "CustomModelData:" in sell
print("total gold recipes:", total_recipes, "unique legacy goods:", len(seen))
for k in sorted(seen):
    print("  ", k, seen[k][0], seen[k][1], "x", seen[k][4], "snbt", len(seen[k][3]))