import gzip, zlib, struct, io
from pathlib import Path
import nbtlib
f = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆\entities\r.-1.0.mca")
data = f.read_bytes(); print("len", len(data)); locs = struct.unpack(">1024I", data[:4096])
for loc in locs:
    if loc == 0: continue
    off = (loc >> 8) * 4096; length = struct.unpack(">I", data[off:off+4])[0]; ctype = data[off+4]; payload = data[off+5:off+4+length]
    print("ctype", ctype, "len", length, "payload head", payload[:5])
    raw = gzip.decompress(payload) if ctype == 1 else zlib.decompress(payload) if ctype == 2 else payload
    print("raw len", len(raw), raw[:8])
    try:
        nbt = nbtlib.parse_nbt(io.BytesIO(raw)); print("keys", list(nbt.keys())[:8]); print("ents", len(nbt.get("Entities", [])))
    except Exception as e:
        import traceback; traceback.print_exc()
    break
