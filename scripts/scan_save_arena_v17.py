# -*- coding: utf-8 -*-
"""只读诊断：扫描正式存档里 boss_arena 维度与主世界的关键实体分布（确认残留的比比东 Boss 模型数量）。"""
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


for label, base in [("boss_arena", SAVE / "dimensions/douluo/boss_arena/entities"),
                    ("overworld", SAVE / "entities")]:
    if not base.exists():
        print(label, "missing")
        continue
    cnt = Counter()
    pos_by = {}
    for fp in sorted(base.glob("*.mca")):
        for idx, ch in chunks_of_mca(fp):
            for e in ch.get("Entities", []):
                eid = str(e.get("id", "?"))
                tags = [str(t) for t in e.get("Tags", [])]
                key = eid.replace("minecraft:", "")
                for t in tags:
                    if t.startswith("dl_boss") or t.startswith("dl_boss_fx") or t == "dl_target_dummy":
                        cnt[t] += 1
                if label == "boss_arena":
                    cnt["<id>" + key] += 1
                    for t in tags:
                        if t.startswith("dl_boss_model_"):
                            pos_by.setdefault(t, []).append([round(float(x), 2) for x in e.get("Pos", [])])
    print("====", label)
    for t, c in sorted(cnt.items()):
        print("  ", t, c)
    for t, ps in pos_by.items():
        print("   POS", t, len(ps), ps[:12])