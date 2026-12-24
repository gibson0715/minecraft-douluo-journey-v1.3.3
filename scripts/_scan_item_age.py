import gzip, zlib, struct, collections
from pathlib import Path
import nbtlib
root = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
tmp = root.parent / "_tmp_chunk.nbt"
ages=[]; total=0; old=0; young=0
for f in (root/"entities").glob("r.*.*.mca"):
    data=f.read_bytes()
    if len(data)<4096: continue
    locs=struct.unpack(">1024I", data[:4096])
    for loc in locs:
        if loc==0: continue
        off=(loc>>8)*4096; length=struct.unpack(">I", data[off:off+4])[0]; ctype=data[off+4]; payload=data[off+5:off+4+length]
        try:
            raw=gzip.decompress(payload) if ctype==1 else zlib.decompress(payload) if ctype==2 else payload
            tmp.write_bytes(raw); nbt=nbtlib.load(str(tmp))
            for e in nbt.get("Entities", []):
                if str(e.get("id",""))=="minecraft:item":
                    a=int(e.get("Age",0)); ages.append(a); total+=1
                    if a>=2400: old+=1
                    else: young+=1
        except Exception: pass
if tmp.exists(): tmp.unlink()
ages.sort()
print("total",total,"old>=2400",old,"young",young,"min",ages[:5],"max",ages[-5:],"median",ages[len(ages)//2])
