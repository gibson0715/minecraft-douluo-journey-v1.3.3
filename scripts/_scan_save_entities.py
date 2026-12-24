import gzip, zlib, struct, io, collections, tempfile, os
from pathlib import Path
import nbtlib
root = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
tmp = root.parent / "_tmp_chunk.nbt"
def scan(dirpath):
    total = collections.Counter(); per_region = {}; coords = []; errors=0; chunks=0
    for f in (dirpath.glob("r.*.*.mca") if dirpath.exists() else []):
        data = f.read_bytes(); cnt = 0
        if len(data) < 4096: continue
        locs = struct.unpack(">1024I", data[:4096])
        for loc in locs:
            if loc == 0: continue
            off = (loc >> 8) * 4096; length = struct.unpack(">I", data[off:off+4])[0]; ctype = data[off+4]; payload = data[off+5:off+4+length]
            try:
                raw = gzip.decompress(payload) if ctype == 1 else zlib.decompress(payload) if ctype == 2 else payload
                tmp.write_bytes(raw)
                nbt = nbtlib.load(str(tmp)); chunks += 1
                for e in nbt.get("Entities", []):
                    eid = str(e.get("id","?")); total[eid] += 1; cnt += 1
                    if any(k in eid for k in ("item","experience","projectile","area_effect")):
                        pos = e.get("Pos"); coords.append((eid, [round(float(x),1) for x in pos]))
            except Exception:
                errors += 1
        per_region[f.name] = cnt
    if tmp.exists(): tmp.unlink()
    return total, per_region, coords, chunks, errors
for name, d in [("overworld", root/"entities"), ("seagod", root/"dimensions/douluo/seagod_realm/entities"), ("boss_arena", root/"dimensions/douluo/boss_arena/entities"), ("tangmen", root/"dimensions/douluo/tangmen_realm/entities"), ("slaughter", root/"dimensions/douluo/slaughter_city/entities")]:
    tot, regions, coords, chunks, errors = scan(d)
    print("==", name, "TOTAL", sum(tot.values()), "chunks", chunks, "errors", errors)
    for k, v in tot.most_common(12): print("   ", k, v)
    if name == "overworld":
        for rn, c in sorted(regions.items(), key=lambda x:-x[1])[:8]: print("   region", rn, c)
    if coords: print("   sample special", coords[:8])
