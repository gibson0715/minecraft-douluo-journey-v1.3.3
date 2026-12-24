# -*- coding: utf-8 -*-
import io, struct, zlib, gzip
from pathlib import Path
import nbtlib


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


roots = [Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world\entities"),
         Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world\dimensions\douluo\boss_arena\entities")]
for root in roots:
    target = [n for n in root.glob("*.mca")]
    count = 0
    for fp in target:
        for idx, ch in chunks_of_mca(fp):
            for e in ch.get("Entities", []):
                tags = [str(t) for t in e.get("Tags", [])]
                if any(t.startswith("dl_t_") for t in tags):
                    count += 1
                    print(root.parent.name, fp.name, "chunk", idx, str(e.get("id")), tags, [round(float(x), 1) for x in e.get("Pos", [])])
    print("scanned", root, "files", len(target), "hits", count)