# -*- coding: utf-8 -*-
"""校验常驻剧情 NPC 在正式世界源 work_gen6/world 中的站位（脚下实心、脚部与头部为空气）。"""
import io, os, re, struct, zlib, gzip, sys
import nbtlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORLDS = {
    "minecraft:overworld": os.path.join(ROOT, "work_gen6", "world", "region"),
    "douluo:slaughter_city": os.path.join(ROOT, "work_gen6", "world", "dimensions", "douluo", "slaughter_city", "region"),
}
NON_SOLID_OK = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:short_grass", "minecraft:grass",
                "minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern", "minecraft:dead_bush", "minecraft:torch",
                "minecraft:wall_torch", "minecraft:redstone_torch", "minecraft:lantern", "minecraft:soul_lantern",
                "minecraft:white_carpet", "minecraft:light_gray_carpet", "minecraft:red_carpet"}
BAD_FLOOR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:water", "minecraft:lava", "minecraft:short_grass",
             "minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern", "minecraft:dead_bush", "minecraft:snow"}
_cache = {}

def chunk_blocks(region_dir, cx, cz):
    key = (region_dir, cx, cz)
    if key in _cache:
        return _cache[key]
    rx, rz = cx >> 5, cz >> 5
    path = os.path.join(region_dir, f"r.{rx}.{rz}.mca")
    if not os.path.exists(path):
        _cache[key] = None
        return None
    data = open(path, "rb").read()
    li = ((cx & 31) + (cz & 31) * 32) * 4
    off = int.from_bytes(data[li:li + 3], "big"); cnt = data[li + 3]
    if off == 0 or cnt == 0:
        _cache[key] = None
        return None
    raw = data[off * 4096:(off + cnt) * 4096]
    ln = struct.unpack(">I", raw[:4])[0]; comp = raw[4]; blob = raw[5:4 + ln]
    if comp == 1:
        buf = gzip.decompress(blob)
    elif comp == 2:
        buf = zlib.decompress(blob)
    elif comp == 3:
        buf = blob
    else:
        raise RuntimeError("unsupported compression %d" % comp)
    nf = nbtlib.File.parse(io.BytesIO(buf))
    c = nf["Data"] if "Data" in nf else nf
    secs = {}
    for s in c.get("sections", []):
        secs[int(s["Y"])] = s
    _cache[key] = secs
    return secs

def block_at(dim, x, y, z):
    region_dir = WORLDS[dim]
    cx, cz = x >> 4, z >> 4
    secs = chunk_blocks(region_dir, cx, cz)
    if secs is None:
        return "minecraft:unloaded"
    sy = y >> 4
    if sy not in secs:
        return "minecraft:air"
    s = secs[sy]
    bs = s["block_states"]
    pal = bs["palette"]
    lx, ly, lz = x & 15, y & 15, z & 15
    p = (ly * 16 + lz) * 16 + lx
    if "data" not in bs:
        v = 0
    else:
        bits = max(4, (len(pal) - 1).bit_length())
        per = 64 // bits
        rawl = [int(q) & 0xFFFFFFFFFFFFFFFF for q in bs["data"]]
        j, kk = p // per, p % per
        if j >= len(rawl):
            return "minecraft:air"
        v = (rawl[j] >> (kk * bits)) & ((1 << bits) - 1)
    if v >= len(pal):
        return "minecraft:air"
    return str(pal[v].get("Name"))

def main():
    src = open(os.path.join(ROOT, "work_gameplay", "scripts", "dl_extra.py"), encoding="utf-8").read()
    m = re.search(r"STORY_NPCS = \[(.*?)\n\]", src, re.S)
    body = m.group(1)
    entries = re.findall(r'dict\(key="([^"]+)", name="([^"]+)",[^)]*?dim="([^"]+)", pos=\((-?\d+), (-?\d+), (-?\d+)\)', body, re.S)
    bad = 0
    for key, name, dim, x, y, z in entries:
        x, y, z = int(x), int(y), int(z)
        floor = block_at(dim, x, y - 1, z)
        feet = block_at(dim, x, y, z)
        head = block_at(dim, x, y + 1, z)
        feet_ok = (feet in NON_SOLID_OK) or ("carpet" in feet)
        ok = floor not in BAD_FLOOR and feet_ok and head in NON_SOLID_OK and "unloaded" not in (floor, feet, head)
        if not ok:
            bad += 1
        print(("OK " if ok else "BAD"), key, name, dim, (x, y, z), "floor=", floor, "feet=", feet, "head=", head)
    print("TOTAL", len(entries), "BAD", bad)
    # 杀戮之都 NPC / 竞技场中心 / 祭坛也顺便校验
    extra = [("douluo:slaughter_city", 0, 40, 334, "血衣"), ("douluo:slaughter_city", 0, 40, 36, "司仪"),
             ("douluo:slaughter_city", -250, 40, 257, "黑市老板"), ("douluo:slaughter_city", -252, 40, 257, "黑市伙计"),
             ("douluo:slaughter_city", 0, 40, 8, "杀戮场对手登场点"), ("douluo:slaughter_city", -249, 40, 259, "黑市传送落点"),
             ("douluo:slaughter_city", 0, 40, 0, "地狱杀戮场中心石雕"), ("douluo:slaughter_city", 0, 40, 338, "入口广场"),
             ("douluo:slaughter_city", 0, 40, 42, "杀戮场传送落点"), ("douluo:slaughter_city", 44, 18, -1244, "唐晨祭坛"),
             ("douluo:slaughter_city", -41, 40, 320, "归途血门按钮")]
    for dim, x, y, z, label in extra:
        floor = block_at(dim, x, y - 1, z); feet = block_at(dim, x, y, z); head = block_at(dim, x, y + 1, z)
        print("EXTRA", label, (x, y, z), "floor=", floor, "feet=", feet, "head=", head)

if __name__ == "__main__":
    main()