import glob, io, struct, zlib
from pathlib import Path
from collections import Counter
import nbtlib

def decode_chunk(data, off, ln, comp):
    raw = data[off+5:off+4+ln]
    if comp == 2: return zlib.decompress(raw)
    if comp == 1: return zlib.decompress(raw, 16+zlib.MAX_WBITS)
    return raw

for label, world in [("server_test", Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world")),
                     ("profile", Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆"))]:
    ent_dir = world / "dimensions/douluo/tangmen_realm/entities"
    ents=[]
    for path in sorted(glob.glob(str(ent_dir / "*.mca"))):
        data=Path(path).read_bytes()
        if len(data) < 8192: continue
        for idx in range(1024):
            loc=struct.unpack(">I", data[idx*4:idx*4+4])[0]
            if not loc: continue
            off=(loc>>8)*4096
            ln=struct.unpack(">I", data[off:off+4])[0]; comp=data[off+4]
            raw=decode_chunk(data,off,ln,comp)
            nbt=nbtlib.File.parse(io.BytesIO(raw))
            for e in nbt.get("Entities",[]):
                ents.append((idx%32, idx//32, dict(e)))
    print("====", label, len(ents), Counter(e.get("id") for _,_,e in ents))
    items=[(cx,cz,e["Pos"],round(float(e.get("Age",0))/20,1)) for cx,cz,e in ents if e.get("id")=="minecraft:item"]
    if items:
        print("item count", len(items), "ages(min,max)", min(i[3] for i in items), max(i[3] for i in items))
        print("sample items", items[:5])
    xs=[float(e["Pos"][0]) for _,_,e in ents]; zs=[float(e["Pos"][2]) for _,_,e in ents]
    if ents: print("bbox x", min(xs), max(xs), "z", min(zs), max(zs))
    print("chunks", sorted(Counter((cx,cz) for cx,cz,_ in ents).items()))
