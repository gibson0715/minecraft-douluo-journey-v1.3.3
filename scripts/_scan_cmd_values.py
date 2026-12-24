# -*- coding: utf-8 -*-
import re, pathlib, collections, sys

root = pathlib.Path(r'D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆\datapacks\douluo_gameplay\data')
hits = collections.defaultdict(set)
for f in root.rglob('*.mcfunction'):
    t = f.read_text(encoding='utf-8', errors='replace')
    for m in re.finditer(r'CustomModelData[:=]\s*(\d+)', t):
        hits[int(m.group(1))].add(str(f.relative_to(root))[:80])
print("distinct CMD values:", len(hits))
for k in sorted(hits):
    if k >= 4000:
        v = sorted(hits[k])
        print(k, len(v), v[:3])
# 也找 summon 以外可能动态算 CMD 的（如 set value 等）
print('--- data modify ... CustomModelData ---')
for f in root.rglob('*.mcfunction'):
    t = f.read_text(encoding='utf-8', errors='replace')
    for i, line in enumerate(t.splitlines()):
        if 'CustomModelData' in line and ':=' not in line and ':' not in line.split('CustomModelData')[1][:1]:
            print(str(f.relative_to(root))[:70], i + 1, line.strip()[:150])