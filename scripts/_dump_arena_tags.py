# -*- coding: utf-8 -*-
"""列出存档 arena 维度里所有实体的 id / tags / pos / CMD。用法: python _dump_arena_tags.py <存档根> [类型过滤]"""
import io, struct, zlib, gzip, sys, collections
from pathlib import Path
import nbtlib

SAVE = Path(sys.argv[1])
filt = sys.argv[2] if len(sys.argv) > 2 else None
base = SAVE / "dimensions/douluo/boss_arena/entities"
cnt = collections.Counter()
detail = []
for fp in sorted(base.glob("*.mca")):
    b = fp.read_bytes()
    if len(b) < 8192:
        continue
    for idx in range(1024):
        loc = struct.unpack_from(">I", b, idx * 4)[0]
        off = loc >> 8
        if off == 0:
            continue
        start = off * 4096
        if start + 5 > len(b):
            continue
        length = struct.unpack_from(">I", b, start)[0]
        comp = b[start + 4]
        data = b[start + 5:start + 4 + length]
        try:
            nb = zlib.decompress(data) if comp == 2 else (gzip.decompress(data) if comp == 1 else data)
            f = nbtlib.File.parse(io.BytesIO(nb))
        except Exception:
            continue
        for e in f.get("Entities", []):
            eid = str(e.get("id", "")).split(":")[-1]
            tags = [str(t) for t in e.get("Tags", [])]
            pos = [round(float(x), 1) for x in e.get("Pos", [])]
            cnt[(eid, tuple(tags))] += 1
            if (filt is None or filt == eid) and len(detail) < 60:
                cmd = None
                try:
                    cmd = int(e["item"]["tag"]["CustomModelData"])
                except Exception:
                    pass
                detail.append((fp.name, eid, cmd, tags[:6], pos))
for k, v in cnt.most_common(30):
    print(v, k[0], list(k[1])[:8])
print('--- detail ---')
for d in detail:
    print(d)