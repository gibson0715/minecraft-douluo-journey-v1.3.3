import gzip, zlib, struct, io, collections
from pathlib import Path
import nbtlib
root = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
tmp = root.parent / "_tmp_chunk.nbt"
items_by_item = collections.Counter(); near = collections.Counter(); item_pos=[]; villager_regions=collections.Counter()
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
                eid=str(e.get("id","?")); pos=[float(x) for x in e.get("Pos",[0,0,0])]
                if eid=="minecraft:item":
                    nm=str(e.get("Item",{}).get("id","?")); items_by_item[nm]+=1
                    dx=pos[0]+1183; dz=pos[2]-616
                    if dx*dx+dz*dz <= 160*160: near[nm]+=1; item_pos.append(pos)
                elif eid=="minecraft:villager":
                    villager_regions[f.name]+=1
        except Exception: pass
if tmp.exists(): tmp.unlink()
print("ITEMS TOTAL", sum(items_by_item.values()))
for k,v in items_by_item.most_common(15): print("  ",k,v)
print("NEAR (-1183,616) within 160:", sum(near.values()))
for k,v in near.most_common(12): print("  ",k,v)
print("VILLAGER REGIONS:", villager_regions.most_common(8))
