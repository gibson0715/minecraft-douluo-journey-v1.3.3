# -*- coding: utf-8 -*-
import re
from pathlib import Path
root = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay")
print("=== rewards")
for p in sorted((root/"boss").glob("reward_*.mcfunction")):
    t = p.read_text(encoding="utf-8")
    def amt(cmd):
        m = re.search(r"CustomModelData:%d,[^\n]*?\}\} (\d+)" % cmd, t)
        return m.group(1) if m else "0"
    ring = "十万年" if "CustomModelData:2105" in t else ("万年" if "CustomModelData:2104" in t else ("千年" if "CustomModelData:2103" in t else ("百年" if "CustomModelData:2102" in t else ("十年" if "CustomModelData:2101" in t else "-"))))
    print(p.stem[7:], amt(2201), amt(2217), amt(2218), ring)
print("=== bt tokens")
for p in sorted((root/"items"/"refund").glob("bt_*.mcfunction")):
    t = p.read_text(encoding="utf-8")
    names = re.findall(r'Name:\'\{"text":"([^"]+)"', t)
    lore = re.findall(r'"text":"([^"]+)"', t)
    print(p.stem, "|", names[:1], "|", " / ".join(l for l in lore[1:5]))
print("=== common items")
for p in sorted((root/"items"/"refund").glob("common_*.mcfunction")):
    t = p.read_text(encoding="utf-8")
    names = re.findall(r'Name:\'\{"text":"([^"]+)"', t)
    cnt = re.search(r"\}\} (\d+)\s*$", t, re.M)
    tell = [l for l in t.splitlines() if l.startswith("tellraw")]
    print(p.stem, "|", names[:1], "|", (tell[-1][:120] if tell else ""))
