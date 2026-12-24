# -*- coding: utf-8 -*-
"""直接读取 Minecraft Anvil (.mca) 区块判断目标坐标处的方块，输出脚下方块与脚/头空间。"""
import io, sys, math, struct, zlib, gzip
from pathlib import Path
import nbtlib

PTS = [
    ("tavern_bloody", "overworld", 1137, 88, -3006),
    ("shenghun_chief", "overworld", -1824, 66, 541),
    ("shenghun_courier", "overworld", -1819, 66, 540),
    ("nuoding_watchman", "overworld", -2085, 68, 253),
    ("suotuo_storyteller", "overworld", -487, 70, 377),
    ("shrek_gatekeeper", "overworld", -491, 68, 667),
    ("xingdou_herbalist", "overworld", 715, 67, -54),
    ("lake_warden", "overworld", 1964, 71, 426),
    ("tiandou_captain", "overworld", 1353, 72, -1680),
    ("qibao_apothecary", "overworld", 598, 84, -1694),
    ("wuhun_archivist", "overworld", 3572, 72, 1046),
    ("pope_servant", "overworld", 3587, 101, 896),
    ("haishen_lampkeeper", "overworld", -3844, 118, 227),
    ("ice_scout", "overworld", 2204, 92, -3198),
    ("shalu_spy", "slaughter_city", -246, 40, 257),
    # 参照点：已知现有 NPC，验证读取正确
    ("REF_shenghun_guide", "overworld", -1822, 66, 542),
    ("REF_tiandou_merchant", "overworld", 1350, 72, -1684),
    ("REF_ice_hunter", "overworld", 2200, 92, -3200),
    ("REF_shalu_broker", "slaughter_city", -250, 40, 257),
]

def region_dir(world, dim):
    if dim == "overworld":
        return world / "region"
    return world / "dimensions" / "douluo" / dim / "region"

_cache = {}
def read_chunk(world, dim, cx, cz):
    key = (str(world), dim, cx, cz)
    if key in _cache: return _cache[key]
    rf = region_dir(world, dim) / f"r.{cx >> 5}.{cz >> 5}.mca"
    if not rf.exists():
        _cache[key] = None; return None
    data = rf.read_bytes()
    idx = (cx & 31) + (cz & 31) * 32
    off = int.from_bytes(data[idx*4:idx*4+3], "big")
    if off == 0:
        _cache[key] = None; return None
    pos = off * 4096
    length = int.from_bytes(data[pos:pos+4], "big")
    ctype = data[pos+4]
    raw = data[pos+5:pos+4+length]
    try:
        if ctype == 2: raw = zlib.decompress(raw)
        elif ctype == 1: raw = gzip.decompress(raw)
        elif ctype == 3: pass
        else: _cache[key] = None; return None
        root = nbtlib.File.parse(io.BytesIO(raw))
        _cache[key] = root
    except Exception as e:
        print("parse err", rf, cx, cz, e)
        _cache[key] = None
    return _cache[key]

def get_block(world, dim, x, y, z):
    cx, cz = x >> 4, z >> 4
    root = read_chunk(world, dim, cx, cz)
    if root is None: return "<chunk_missing>"
    sec_y = y >> 4
    sec = None
    for s in root.get("sections", []):
        if int(s.get("Y", 999)) == sec_y:
            sec = s; break
    if sec is None: return "minecraft:air"
    bs = sec.get("block_states")
    if bs is None: return "minecraft:air"
    pal = list(bs.get("palette", []))
    if not pal: return "minecraft:air"
    ly, lz, lx = y & 15, z & 15, x & 15
    idx = ly * 256 + lz * 16 + lx
    if len(pal) == 1:
        pe = pal[0]
    else:
        data = list(bs.get("data", []))
        bits = max(4, math.ceil(math.log2(len(pal))))
        per_long = 64 // bits
        li = idx // per_long
        if li >= len(data): return "minecraft:air"
        val = int(data[li]) & 0xFFFFFFFFFFFFFFFF
        shift = (idx % per_long) * bits
        pi = (val >> shift) & ((1 << bits) - 1)
        if pi >= len(pal): return f"<bad_pal:{pi}>"
        pe = pal[pi]
    name = str(pe.get("Name", "minecraft:air"))
    props = pe.get("Properties")
    if props: name += "[" + ",".join(f"{k}={v}" for k, v in sorted(props.items())) + "]"
    return name

def main():
    world = Path(sys.argv[1])
    print("WORLD", world)
    for key, dim, x, y, z in PTS:
        col = []
        for yy in range(y+2, y-5, -1):
            col.append(f"{yy}:{get_block(world, dim, x, yy, z)}")
        print(f"{key:22s} {dim} ({x},{y},{z})")
        print("   " + " | ".join(col))

if __name__ == "__main__":
    main()