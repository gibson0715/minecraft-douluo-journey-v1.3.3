# -*- coding: utf-8 -*-
"""列出存档 arena 维度里所有实体的 id / tags / CMD（精简）。用法: python _dump_arena_full.py <存档根> [过滤]"""
import sys, pathlib, nbtlib

root = pathlib.Path(sys.argv[1])
filt = sys.argv[2] if len(sys.argv) > 2 else ""
ent = root / 'dimensions' / 'douluo' / 'boss_arena' / 'entities'
if not ent.exists():
    ent = root / 'dimensions' / 'douluo' / 'boss_arena' / 'entities'
n = 0
for f in sorted(ent.glob('*.mca')):
    if f.stat().st_size == 0:
        continue
    try:
        mca = nbtlib.load(f)
    except Exception as ex:
        print('skip', f.name, ex)
        continue
    for key, region in mca.items():
        for chunk in region.values():
            for e in chunk.get('Entities', []):
                nbt = e.get('nbt', {})
                idn = str(nbt.get('id', '?'))
                if filt and filt not in idn:
                    continue
                tags = [str(t) for t in nbt.get('Tags', [])]
                pos = nbt.get('Pos')
                pos = [round(float(p), 1) for p in pos] if pos is not None else None
                n += 1
                if n <= 120:
                    print(f.name, idn, 'tags=', tags, 'pos=', pos)
print('total listed', n)