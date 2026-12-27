"""Offline, copy-only reader and writer for the pristine 1.4.1 Anvil map."""
import io
import json
from collections import defaultdict
from pathlib import Path
import shutil
import struct
import zlib

import nbtlib as nb
import numpy as np


def region(dim, cx, cz):
    folder = Path("dimensions/douluo/slaughter_city") if dim else Path()
    return folder/"region"/f"r.{cx//32}.{cz//32}.mca", (cx % 32) + 32*(cz % 32)


def read_chunk(f, slot):
    f.seek(slot*4)
    offset = int.from_bytes(f.read(4), "big")
    if not offset:
        return
    f.seek((offset >> 8)*4096)
    size = int.from_bytes(f.read(4), "big")
    assert size+4 <= (offset & 255)*4096 and offset >> 8 >= 2
    data = f.read(size)
    assert len(data) == size and data[0] in (1, 2, 3)
    payload = data[1:] if data[0] == 3 else zlib.decompress(data[1:], 31 if data[0] == 1 else 15)
    return nb.File.parse(io.BytesIO(payload))


def unpack(states):
    if len(states["palette"]) == 1:
        return np.zeros(4096, dtype=np.uint16)
    bits = max(4, (len(states["palette"])-1).bit_length())
    shifts = np.arange(64//bits, dtype="uint64")*bits
    words = np.asarray(states["data"], dtype=">i8").view(">u8")
    return (words[:, None] >> shifts).ravel()[:4096].astype(np.uint16) & ((1 << bits)-1)


def pack(states, values):
    bits = max(4, (len(states["palette"])-1).bit_length())
    span = 64//bits
    padded = np.pad(values.astype("uint64"), (0, (-4096) % span))
    words = (padded.reshape(-1, span) << (np.arange(span, dtype="uint64")*bits)).sum(axis=1)
    states["data"] = nb.LongArray(words.view("int64"))


def name(block):
    return str(block["Name"]).removeprefix("minecraft:")


def state(spec):
    kind, _, props = spec.partition("[")
    b = nb.Compound(Name=nb.String(kind if ":" in kind else "minecraft:"+kind))
    if props:
        b["Properties"] = nb.Compound({k: nb.String(v) for k, v in
            (pair.split("=") for pair in props.rstrip("]").split(","))})
    return b


def sample(root, site):
    dim, _, x, y, z = site
    palette = ["air"]
    indices = {"air": 0, "void_air": 0, "cave_air": 0}
    volume = np.zeros((88,161,161), dtype=np.uint16)
    entities = []
    for cx in range((x-80)//16, (x+80)//16+1):
        for cz in range((z-80)//16, (z+80)//16+1):
            path, slot = region(dim,cx,cz)
            if not (root/path).exists():
                continue
            with (root/path).open("rb") as f:
                chunk = read_chunk(f, slot)
            if not chunk:
                continue
            entities.extend((int(e["x"])-x, int(e["y"])-y, int(e["z"])-z)
                            for e in chunk.get("block_entities", []))
            for sec in chunk["sections"]:
                start = (int(sec["Y"])*16-y+16, cz*16-z+80, cx*16-x+80)
                if start[0] <= -16 or start[0] >= 88 or "block_states" not in sec:
                    continue
                states = sec["block_states"]
                ids = []
                for block in states["palette"]:
                    n = name(block)
                    if n not in indices:
                        indices[n] = len(palette)
                        palette.append(n)
                    ids.append(indices[n])
                target = tuple(slice(max(i,0), min(i+16,l)) for i,l in zip(start, volume.shape))
                src = tuple(slice(max(-i,0), min(16,l-i)) for i,l in zip(start, volume.shape))
                volume[target] = np.array(ids, dtype="uint16")[unpack(states).reshape(16,16,16)[src]]
    return volume, palette, entities


SIGN_TEXT = {}


def inscribe(x,y,z):
    lines = SIGN_TEXT[x,y,z]
    def face(text):
        return nb.Compound(messages=nb.List[nb.String]([nb.String(json.dumps({"text":t},ensure_ascii=False))
                                                       for t in text]),
                           color=nb.String("black"),has_glowing_text=nb.Byte(0))
    return nb.Compound(id=nb.String("minecraft:sign"),x=nb.Int(x),y=nb.Int(y),z=nb.Int(z),
                       is_waxed=nb.Byte(1),front_text=face(lines),back_text=face([""]*4))


def patch(chunk, edits):
    assert int(chunk["DataVersion"]) == 3465 and chunk["Status"].endswith("full")
    sections = {int(s["Y"]): s for s in chunk["sections"]}
    protected = {(int(b["x"]), int(b["y"])+dy, int(b["z"]))
                 for b in chunk["block_entities"] for dy in (0,1,2)}
    changed = {}
    for (x,y,z), (old,new,_) in edits:
        assert (x,y,z) not in protected
        assert (x//16,z//16) == (chunk["xPos"], chunk["zPos"])
        if "_wall_sign[" in new:
            chunk["block_entities"].append(inscribe(x,y,z))
        sy = y//16
        st = sections[sy]["block_states"]
        if sy not in changed:
            changed[sy] = unpack(st), {}
        indices, cache = changed[sy]
        pos = (x%16)+(z%16)*16+(y%16)*256
        p = st["palette"]
        assert name(p[int(indices[pos])]) == old, (x,y,z,old,name(p[int(indices[pos])]))
        if new not in cache:
            b = state(new)
            if b not in p:
                p.append(b)
            cache[new] = p.index(b)
        indices[pos] = cache[new]
    for sy, (indices, _) in changed.items():
        pack(sections[sy]["block_states"], indices)
    # Let 1.20.1 regenerate light and all heightmaps with the actual installed blocks.
    chunk.pop("isLightOn",None)
    chunk.pop("Heightmaps",None)
    for sec in sections.values():
        sec.pop("BlockLight", None)
        sec.pop("SkyLight", None)
    buf = io.BytesIO()
    chunk.write(buf)
    return b"\x02"+zlib.compress(buf.getvalue())


def verify(before, after, edits):
    # Compare every decoded section, including all unchanged cells and block entities.
    expected = list(before["block_entities"])
    expected.extend(inscribe(x,y,z) for (x,y,z),(_,new,_) in edits if "_wall_sign[" in new)
    assert expected == list(after["block_entities"])
    for k in before.keys()-{"isLightOn","Heightmaps","sections","block_entities"}:
        assert before[k] == after[k], k
    for s,t in zip(before["sections"],after["sections"],strict=True):
        sy = int(s["Y"])
        assert s["Y"] == t["Y"] and s.get("biomes") == t.get("biomes")
        if "block_states" not in s:
            continue
        a,b = s["block_states"], t["block_states"]
        assert a["palette"] == b["palette"][:len(a["palette"])]
        lhs,rhs = unpack(a), unpack(b)
        for (x,y,z), (_,spec,_) in edits:
            if y//16 == sy:
                slot = x%16+(z%16)*16+(y%16)*256
                assert b["palette"][int(rhs[slot])] == state(spec)
                lhs[slot] = rhs[slot]
        assert np.array_equal(lhs,rhs)


def write_copy(root, dest, changes, regions_only=False):
    assert root.exists() and not dest.exists() and not dest.is_relative_to(root)
    assert (root/"level.dat").is_file() and not (root/"session.lock").exists()
    groups = defaultdict(lambda: defaultdict(list))
    for (dim,x,y,z), edit in changes.items():
        path, slot = region(dim,x//16,z//16)
        groups[path][slot].append(((x,y,z),edit))
    dest.mkdir(parents=True)
    for file in root.rglob("*"):
        assert not file.is_symlink() and file.resolve().is_relative_to(root)
        path = file.relative_to(root)
        if file.is_dir():
            (dest/path).mkdir(exist_ok=True)
        elif not regions_only and path != Path("level.dat") and path not in groups:
            shutil.copyfile(file,dest/path)
    for path, chunks in sorted(groups.items()):
        with (root/path).open("rb") as src, (dest/path).open("xb+") as dst:
            # Preserve original sector offsets where possible, otherwise append.
            shutil.copyfileobj(src,dst)
            for slot, edits in chunks.items():
                blob = patch(read_chunk(src,slot), edits)
                size = (4+len(blob)+4095)//4096
                assert size < 256
                src.seek(4*slot)
                original = int.from_bytes(src.read(4),"big")
                off = original>>8 if size <= (original&255) else dst.seek(0,2)//4096
                dst.seek(4*slot)
                dst.write(struct.pack(">I", (off<<8)|size))
                dst.seek(off*4096)
                dst.write(struct.pack(">I",len(blob))+blob)
                dst.write(bytes(4096*size-len(blob)-4))
        with (root/path).open("rb") as src, (dest/path).open("rb") as dst:
            for slot, edits in chunks.items():
                verify(read_chunk(src,slot),read_chunk(dst,slot),edits)
        print(path,len(chunks),"chunks verified",flush=True)
    if not regions_only:
        shutil.copyfile(root/"level.dat",dest/"level.dat")
    return {str(k):len(v) for k,v in groups.items()}
