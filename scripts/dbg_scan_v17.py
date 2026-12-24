# -*- coding: utf-8 -*-
"""临时诊断（只读）：统计测试服存档各维度里 dl_story_* 实体分布，定位 24 份紫色教皇模型来源。"""
import io
import struct
import zlib
import gzip
from pathlib import Path
from collections import Counter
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


for label, base in [("overworld", SAVE / "entities"), ("boss_arena", SAVE / "dimensions/douluo/boss_arena/entities"),
                    ("slaughter_city", SAVE / "dimensions/douluo/slaughter_city/entities")]:
    if not base.exists():
        print(label, "missing")
        continue
    cnt = Counter()
    pos_by_tag = {}
    for fp in sorted(base.glob("*.mca")):
        for idx, ch in chunks_of_mca(fp):
            for e in ch.get("Entities", []):
                tags = [str(t) for t in e.get("Tags", [])]
                for t in tags:
                    if t.startswith("dl_story"):
                        cnt[t] += 1
                if "dl_story_model_bi_dong" in tags:
                    pos_by_tag.setdefault("bi_dong", []).append([round(float(x), 1) for x in e.get("Pos", [])])
    print("====", label)
    for t, c in sorted(cnt.items()):
        if t.startswith("dl_story") and not t.startswith("dl_story_model_") or t == "dl_story_model_bi_dong":
            print("  ", t, c)
    print("   bi_dong model positions:", len(pos_by_tag.get("bi_dong", [])), pos_by_tag.get("bi_dong", [])[:30])