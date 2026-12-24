# -*- coding: utf-8 -*-
import struct, zlib, sys, io
import nbtlib

def load_chunk(mca, cx, cz):
    with open(mca, "rb") as f:
        f.seek(4 * ((cx & 31) + (cz & 31) * 32))
        loc = f.read(4)
        off = struct.unpack(">I", b"\x00" + loc[:3])[0]
        cnt = loc[3]
        if off == 0 or cnt == 0:
            return None
        f.seek(off * 4096)
        length, ctype = struct.unpack(">IB", f.read(5))
        data = f.read(length - 1)
        if ctype == 2:
            data = zlib.decompress(data)
        return nbtlib.File.parse(io.BytesIO(data))

def block_at(chunk, x, y, z):
    sy = y >> 4
    for sec in chunk.get("sections", []):
        if int(sec["Y"]) == sy:
            bs = sec.get("block_states")
            if bs is None:
                return "minecraft:air"
            pal = bs["palette"]
            if len(pal) == 1:
                return str(pal[0]["Name"])
            data = bs["data"]
            bits = max(4, (len(pal) - 1).bit_length())
            per = 64 // bits
            idx = ((y & 15) * 256) + ((z & 15) * 16) + (x & 15)
            li = idx // per
            off = (idx % per) * bits
            v = (int(data[li]) >> off) & ((1 << bits) - 1)
            return str(pal[v]["Name"])
    return "minecraft:air"

def scan(world, label):
    print("=== " + label)
    reg = world + "/dimensions/douluo/slaughter_city/region"
    for z in (-220, -300, -430, -730, -1010, -1100):
        cx, cz = 0, z >> 4
        ch = load_chunk(f"{reg}/r.{cx>>5}.{cz>>5}.mca", cx, cz)
        if ch is None:
            print(f"  z={z}: chunk missing ({cx},{cz})"); continue
        col = []
        for y in range(46, 6, -1):
            b = block_at(ch, 0, y, z)
            if b != "minecraft:air" and "cave_air" not in b:
                col.append((y, b.replace("minecraft:", "")))
        print(f"  z={z}: " + (", ".join(f"{y}:{b}" for y, b in col[:8]) if col else "EMPTY COLUMN"))

scan(r"D:\Users\32088\桌面\mc\work_gen6\world", "gen6_world")
scan(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world", "server_test")
