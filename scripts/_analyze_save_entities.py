# -*- coding: utf-8 -*-
import io, os, sys, struct, zlib, gzip, collections
from pathlib import Path
import nbtlib

SAVE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")

def iter_region(path):
    data = path.read_bytes()
    if len(data) < 4096:
        return
    for i in range(1024):
        loc = struct.unpack(">I", data[i*4:i*4+4])[0]
        if loc == 0:
            continue
        off = (loc >> 8) * 4096
        length = loc & 0xFF
        if off + 5 > len(data):
            continue
        # length here is sectors; actual first 4 bytes = byte length
        raw_len = struct.unpack(">I", data[off:off+4])[0]
        comp = data[off+4]
        payload = data[off+5:off+4+raw_len]
        try:
            if comp == 1:
                raw = gzip.decompress(payload)
            elif comp == 2:
                raw = zlib.decompress(payload)
            elif comp == 3:
                raw = payload
            else:
                continue
            nbt = nbtlib.File.parse(io.BytesIO(raw))
            yield nbt
        except Exception as e:
            print(f"  [chunk parse fail] {path.name} idx={i}: {e}")

def analyze(label, ent_dirs):
    total = collections.Counter()
    tags = collections.Counter()
    chunks_big = []
    for d in ent_dirs:
        for f in sorted(d.glob("*.mca")):
            if f.stat().st_size < 4096:
                continue
            for nbt in iter_region(f):
                ents = nbt.get("Entities", [])
                if len(ents) >= 80:
                    chunks_big.append((len(ents), f.name))
                for e in ents:
                    tid = str(e.get("id", "?"))
                    total[tid] += 1
                    for t in e.get("Tags", []):
                        tags[str(t)] += 1
    print(f"\n===== {label} total entities={sum(total.values())} =====")
    for k, v in total.most_common(25):
        print(f"  {v:6d}  {k}")
    print("  -- top tags --")
    for k, v in tags.most_common(25):
        print(f"  {v:6d}  {k}")
    print("  -- chunks with >=80 entities --")
    for n, name in sorted(chunks_big, reverse=True)[:20]:
        print(f"  {n:5d}  {name}")

if __name__ == "__main__":
    analyze("overworld", [SAVE/"entities"])
    for dim in ["slaughter_city", "boss_arena", "seagod_realm", "tangmen_realm", "scarlet_altar"]:
        d = SAVE/"dimensions"/"douluo"/dim/"entities"
        if d.exists():
            analyze(dim, [d])