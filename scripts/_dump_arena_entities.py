# -*- coding: utf-8 -*-
import io, struct, zlib, gzip
from pathlib import Path
import nbtlib

SAVE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")

def chunks_of_mca(p):
    b = Path(p).read_bytes()
    if len(b) < 8192: return
    for idx in range(1024):
        loc = struct.unpack_from(">I", b, idx*4)[0]
        off = loc >> 8; cnt = loc & 255
        if off == 0 or cnt == 0: continue
        start = off*4096
        if start+5 > len(b): continue
        length = struct.unpack_from(">I", b, start)[0]
        comp = b[start+4]
        raw = b[start+5:start+4+length]
        try:
            if comp == 2: data = zlib.decompress(raw)
            elif comp == 1: data = gzip.decompress(raw)
            elif comp == 3: data = raw
            else: continue
            yield idx, nbtlib.File.parse(io.BytesIO(data))
        except Exception as e:
            pass

base = SAVE / "dimensions/douluo/boss_arena/entities"
for fp in sorted(base.glob("*.mca")):
    for idx, ch in chunks_of_mca(fp):
        for e in ch.get("Entities", []):
            eid = str(e.get("id",""))
            if eid == "minecraft:item_display":
                tags = [str(t) for t in e.get("Tags", [])]
                if "dl_mod_fx" in tags: continue
                try: cmd = int(e["item"]["tag"]["CustomModelData"])
                except Exception: cmd = None
                tr = e.get("transformation", {})
                sc = [round(float(x),2) for x in tr.get("scale", [])]
                lr = [round(float(x),3) for x in tr.get("left_rotation", [])]
                rr = [round(float(x),3) for x in tr.get("right_rotation", [])]
                print("DISP", tags, "CMD", cmd, "pos", [round(float(x),1) for x in e.get("Pos",[])], "scale", sc, "lr", lr, "rr", rr)
            else:
                pos = [round(float(x),1) for x in e.get("Pos",[])]
                tags = [str(t) for t in e.get("Tags", [])]
                extra = ""
                if eid == "minecraft:magma_cube":
                    extra = "Health=" + str(e.get("Health")) + " Size=" + str(e.get("Size"))
                print("ENT", eid, tags, "pos", pos, extra)
