# -*- coding: utf-8 -*-
"""只读诊断：列出正式存档 boss_arena 中全部 item_display 的标签和 CustomModelData。"""
import io
import struct
import zlib
import gzip
from pathlib import Path
from collections import Counter
import nbtlib

SAVE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")


def chunks_of_mca(p):
    b = Path(p).read_bytes()
    if len(b) < 8192:
        return
    for idx in range(1024):
        loc = struct.unpack_from(">I", b, idx * 4)[0]
        off = loc >> 8
        cnt = loc & 255
        if off == 0 or cnt == 0:
            continue
        start = off * 4096
        if start + 5 > len(b):
            continue
        length = struct.unpack_from(">I", b, start)[0]
        comp = b[start + 4]
        raw = b[start + 5:start + 4 + length]
        try:
            if comp == 2:
                data = zlib.decompress(raw)
            elif comp == 1:
                data = gzip.decompress(raw)
            elif comp == 3:
                data = raw
            else:
                continue
            yield idx, nbtlib.File.parse(io.BytesIO(data))
        except Exception:
            pass


base = SAVE / "dimensions/douluo/boss_arena/entities"
c = Counter()
samples = {}
for fp in sorted(base.glob("*.mca")):
    for idx, ch in chunks_of_mca(fp):
        for e in ch.get("Entities", []):
            if str(e.get("id", "")) != "minecraft:item_display":
                continue
            tags = tuple(sorted(str(t) for t in e.get("Tags", [])))
            try:
                cmd = int(e["item"]["tag"]["CustomModelData"])
            except Exception:
                cmd = None
            key = (tags, cmd)
            c[key] += 1
            samples.setdefault(key, [round(float(x), 1) for x in e.get("Pos", [])])
for k, v in c.most_common(40):
    print(v, k[0], "CMD=", k[1], "e.g.", samples[k])