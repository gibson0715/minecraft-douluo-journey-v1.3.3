# -*- coding: utf-8 -*-
"""临时诊断：读取玩家存档位置/标签，以及所在维度附近实体列表（只读）。"""
import math, struct, zlib, gzip, io
from pathlib import Path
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


def main():
    pd = next((SAVE / "playerdata").glob("*.dat"))
    d = nbtlib.load(str(pd))
    pos = [float(x) for x in d["Pos"]]
    dim = str(d.get("Dimension"))
    print("PLAYER POS", pos, "DIM", dim)
    print("TAGS", [str(t) for t in d.get("Tags", [])])
    if dim == "minecraft:overworld":
        base = SAVE / "entities"
    else:
        ns, name = dim.split(":")
        base = SAVE / "dimensions" / ns / name / "entities"
    print("ENTITY DIR", base)
    rows = []
    for fp in sorted(base.glob("*.mca")):
        for idx, ch in chunks_of_mca(fp):
            ents = ch.get("Entities", [])
            for e in ents:
                ep = e.get("Pos")
                if ep is None:
                    continue
                ep = [float(x) for x in ep]
                dist = ((ep[0] - pos[0]) ** 2 + (ep[1] - pos[1]) ** 2 + (ep[2] - pos[2]) ** 2) ** 0.5
                tags = [str(t) for t in e.get("Tags", [])]
                cmd = None
                item = e.get("item")
                if item is not None:
                    tag = item.get("tag")
                    if tag is not None and "CustomModelData" in tag:
                        cmd = int(tag["CustomModelData"])
                rows.append((dist, str(e.get("id")), ep, cmd, tags, e))
    rows.sort(key=lambda r: r[0])
    print("TOTAL ENTITIES", len(rows))
    for dist, eid, ep, cmd, tags, e in rows[:80]:
        print("%-26s d=%5.1f pos=(%.1f,%.1f,%.1f) cmd=%s tags=%s" % (
            eid, dist, ep[0], ep[1], ep[2], cmd, ",".join(tags)[:170]))


if __name__ == "__main__":
    main()
