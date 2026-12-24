# -*- coding: utf-8 -*-
"""临时诊断：全存档扫描 比比东模型（4005/7001）item_display 的位置与标签。"""
import struct, zlib, gzip, sys, io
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
            data = zlib.decompress(raw) if comp == 2 else (gzip.decompress(raw) if comp == 1 else raw)
            yield idx, nbtlib.File.parse(io.BytesIO(data))
        except Exception:
            pass


def scan(dim_dir, label, pos_filter=None):
    ent_dir = dim_dir / "entities"
    if not ent_dir.exists():
        return
    found = []
    for fp in sorted(ent_dir.glob("*.mca")):
        for idx, ch in chunks_of_mca(fp):
            for e in ch.get("Entities", []):
                if str(e.get("id")) != "minecraft:item_display":
                    continue
                item = e.get("item")
                if item is None:
                    continue
                tag = item.get("tag")
                cmd = None
                if tag is not None and "CustomModelData" in tag:
                    cmd = int(tag["CustomModelData"])
                if cmd in (4005, 7001, 4001, 4002, 1006, 5306, 5161, 5162, 5163, 5165):
                    ep = [float(x) for x in e["Pos"]]
                    tags = [str(t) for t in e.get("Tags", [])]
                    found.append((cmd, ep, tags, e))
    print("== %s: %d interesting displays ==" % (label, len(found)))
    from collections import Counter
    print(Counter(c for c, _, _, _ in found))
    for cmd, ep, tags, e in found:
        if cmd in (4005, 7001, 1006):
            tr = e.get("transformation")
            sc = None
            if tr is not None and "scale" in tr:
                sc = [round(float(x), 2) for x in tr["scale"]]
            print("  cmd=%d pos=(%.1f,%.1f,%.1f) scale=%s tags=%s" % (cmd, ep[0], ep[1], ep[2], sc, ",".join(tags)[:140]))


def main():
    scan(SAVE, "overworld")
    for sub in ("douluo/boss_arena", "douluo/slaughter_city"):
        p = SAVE / "dimensions" / sub
        if p.exists():
            scan(p, sub)


if __name__ == "__main__":
    main()
