# -*- coding: utf-8 -*-
"""只读诊断：统计玩家存档主世界中魂兽载体 / 模型的配对情况、与玩家的距离、是否带模型。"""
import io
import struct
import zlib
from pathlib import Path
import nbtlib

SAVE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")


def chunks_of_mca(p):
    b = Path(p).read_bytes()
    if len(b) < 8192:
        return
    for idx in range(1024):
        loc = struct.unpack_from(">I", b, idx * 4)[0]
        off = loc >> 8
        cnt = loc & 255
        if off == 0 or cnt == 0:
            continue
        start = off * 4096
        if start + 5 > len(b):
            continue
        length = struct.unpack_from(">I", b, start)[0]
        comp = b[start + 4]
        raw = b[start + 5:start + 4 + length]
        try:
            if comp == 2:
                data = zlib.decompress(raw)
            elif comp == 1:
                import gzip
                data = gzip.decompress(raw)
            elif comp == 3:
                data = raw
            else:
                continue
            yield idx, nbtlib.File.parse(io.BytesIO(data))
        except Exception:
            pass


def main():
    print("== players ==")
    players = []
    for pd in sorted((SAVE / "playerdata").glob("*.dat")):
        try:
            d = nbtlib.load(str(pd))
        except Exception as ex:
            print(pd.name, "ERR", ex)
            continue
        pos = [float(x) for x in d["Pos"]]
        dim = str(d.get("Dimension"))
        players.append((pd.stem, dim, pos))
        print(pd.name, dim, [round(x, 1) for x in pos], "Health", d.get("Health"))
    if not players:
        return
    ppos = [p for p in players if p[1] == "minecraft:overworld"]
    ref = ppos[0][2] if ppos else players[0][2]

    base = SAVE / "entities"
    rows = []
    for fp in sorted(base.glob("*.mca")):
        for idx, ch in chunks_of_mca(fp):
            for e in ch.get("Entities", []):
                rows.append(e)

    print("TOTAL overworld entities saved:", len(rows))

    carriers = []
    models = []
    for e in rows:
        tags = [str(t) for t in e.get("Tags", [])]
        eid = str(e.get("id"))
        if "dl_soulbeast" in tags:
            carriers.append(e)
        if "dl_soulbeast_model" in tags:
            models.append(e)

    print("carriers:", len(carriers), "models:", len(models))

    from collections import Counter
    print("carrier types:", Counter(str(c.get("id")) for c in carriers))
    print("model types:", Counter(str(m.get("id")) for m in models))
    inv_c = Counter(int(c.get("Invisible", 0)) for c in carriers)
    print("carrier Invisible flag:", dict(inv_c))
    has_pass = sum(1 for c in carriers if len(c.get("Passengers", [])) > 0)
    print("carriers with Passenger NBT:", has_pass, "/", len(carriers))

    def pos_of(e):
        p = e.get("Pos")
        return [float(x) for x in p] if p is not None else None

    # 统计离参考玩家 128 格内 / 外的数量，以及有模型 riders 的数量等
    near = 0
    near_nomodel = 0
    far = 0
    nomodel_total = 0
    samples = []
    for c in carriers:
        p = pos_of(c)
        if p is None:
            continue
        d = ((p[0] - ref[0]) ** 2 + (p[1] - ref[1]) ** 2 + (p[2] - ref[2]) ** 2) ** 0.5
        has_disp = False
        for pe in c.get("Passengers", []):
            pt = [str(t) for t in pe.get("Tags", [])]
            if "dl_soulbeast_model" in pt:
                has_disp = True
        if not has_disp:
            nomodel_total += 1
        if d <= 128:
            near += 1
            if not has_disp:
                near_nomodel += 1
        else:
            far += 1
        if len(samples) < 25 and d <= 128:
            tags = [str(t) for t in c.get("Tags", [])]
            samples.append((round(d, 1), str(c.get("id")), [round(x, 1) for x in p], has_disp,
                            int(c.get("Invisible", 0)), c.get("Health"), ",".join(tags)[:120]))
    print("near(<=128):", near, "near_without_model_passenger:", near_nomodel, "far:", far, "no_passenger_total:", nomodel_total)
    print("--- nearest 25 carriers ---")
    for s in sorted(samples)[:25]:
        print(s)

    # 模型实体的独立位置、riding 情况
    if models:
        print("--- model samples ---")
        for m in models[:8]:
            print(str(m.get("id")), [round(float(x), 1) for x in m.get("Pos", [])],
                  "Passengers:", len(m.get("Passengers", [])), "Tags:", [str(t) for t in m.get("Tags", [])])
    # 是否有其它挂载：检查 carrier 的 Passengers NBT 内是否含模型
    # 玩家附近所有实体类型统计（<=128）
    c2 = Counter()
    for e in rows:
        p = pos_of(e)
        if p is None:
            continue
        d = ((p[0] - ref[0]) ** 2 + (p[1] - ref[1]) ** 2 + (p[2] - ref[2]) ** 2) ** 0.5
        if d <= 128:
            c2[str(e.get("id"))] += 1
    print("nearby entity types:", c2.most_common(20))


if __name__ == "__main__":
    main()