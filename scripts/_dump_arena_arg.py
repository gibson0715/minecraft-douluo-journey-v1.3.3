# -*- coding: utf-8 -*-
"""转储任意存档 boss_arena 维度实体（命令行第一个参数 = 存档根目录）。"""
import io, struct, zlib, gzip, collections, sys
from pathlib import Path
import nbtlib

SAVE = Path(sys.argv[1])
base = SAVE / "dimensions/douluo/boss_arena/entities"
rows = []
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
        except Exception as e:
            print("bad chunk", fp.name, idx, e)
            continue
        for e in f.get("Entities", []):
            eid = str(e.get("id", "")).split(":")[-1]
            tags = [str(t) for t in e.get("Tags", [])]
            pos = [round(float(x), 1) for x in e.get("Pos", [])]
            cmd = None
            sc = None
            if eid == "item_display":
                try:
                    cmd = int(e["item"]["tag"]["CustomModelData"])
                except Exception:
                    pass
                tr = e.get("transformation", {})
                try:
                    sc = [round(float(x), 2) for x in tr.get("scale", [])]
                except Exception:
                    sc = None
            rows.append((fp.name, eid, cmd, sc, tags, pos))
print("total entities", len(rows))
c = collections.Counter((r[1], r[2]) for r in rows)
for k, v in c.most_common(40):
    print("  ", k, v)
print("--- detail ---")
for r in rows[:200]:
    print(r[0], r[1], "CMD", r[2], "scale", r[3], r[4][:5], r[5])