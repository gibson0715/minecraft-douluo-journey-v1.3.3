# -*- coding: utf-8 -*-
"""临时诊断（只读）：列出 boss_arena 维度存档里的全部实体，验证 execute in douluo:boss_arena 是否真的作用在该维度。"""
import io
import struct
import zlib
import gzip
from pathlib import Path
import nbtlib

SAVE = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world")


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


for label, base in [("boss_arena", SAVE / "dimensions/douluo/boss_arena/entities"),
                    ("overworld", SAVE / "entities")]:
    print("=====", label)
    n = 0
    near = []
    for fp in sorted(base.glob("*.mca")):
        for idx, ch in chunks_of_mca(fp):
            for e in ch.get("Entities", []):
                n += 1
                ep = [float(x) for x in e.get("Pos", [0, 0, 0])]
                tags = [str(t) for t in e.get("Tags", [])]
                if label == "boss_arena" or (abs(ep[0]) < 30 and abs(ep[2]) < 30 and 20 < ep[1] < 45):
                    near.append((str(e.get("id")), [round(x, 1) for x in ep], tags[:4]))
    print("total entities in", label, "=", n)
    for r in near[:40]:
        print("  ", r)