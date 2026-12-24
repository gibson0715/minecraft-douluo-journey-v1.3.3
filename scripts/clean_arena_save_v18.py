# -*- coding: utf-8 -*-
"""v18：离线清理正式存档 boss_arena 维度 entities/*.mca 中残留的孤儿实体。
清理对象（仅限 douluo:boss_arena 维度）：
  - 任意带 dl_boss* 标签的实体（dl_boss 本体 / dl_boss_model_* 模型 / dl_boss_anchor_* / dl_boss_fx / dl_boss_armed_*）
  - 带 dl_mod_fx / dl_ult_vfx 标签的玩家魂技残留特效
  - 带 dl_wuhun_model 标签的旧武魂展示模型（读档后 PERSIST 已空，无人认领）
其余实体原样保留；修改前自动备份原文件。"""
import io
import os
import shutil
import struct
import time
import zlib
from pathlib import Path

import nbtlib

SAVE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆")
BASE = SAVE / "dimensions/douluo/boss_arena/entities"
BACKUP = Path(r"D:\Users\32088\桌面\mc\work_gameplay\backup") / ("arena_clean_" + time.strftime("%Y%m%d_%H%M%S"))


def stale(e):
    tags = [str(t) for t in e.get("Tags", [])]
    if any(t.startswith("dl_boss") for t in tags):
        return True
    if "dl_mod_fx" in tags or "dl_ult_vfx" in tags:
        return True
    if "dl_wuhun_model" in tags:
        return True
    return False


def region_files():
    return sorted(p for p in BASE.glob("*.mca") if p.stat().st_size >= 8192)


backup_dir = BACKUP / "boss_arena_entities"
backup_dir.mkdir(parents=True, exist_ok=True)
for fp in region_files():
    shutil.copy2(fp, backup_dir / fp.name)
print("backup ->", backup_dir)

grand_removed = 0
for fp in region_files():
    b = bytearray(fp.read_bytes())
    chunks = []  # (idx, ts, payload_bytes含4字节长度+1字节压缩+数据, 已补零到4096)
    for idx in range(1024):
        loc = struct.unpack_from(">I", b, idx * 4)[0]
        ts = struct.unpack_from(">I", b, 4096 + idx * 4)[0]
        off = loc >> 8
        cnt = loc & 255
        if off == 0 or cnt == 0:
            continue
        start = off * 4096
        length = struct.unpack_from(">I", b, start)[0]
        comp = b[start + 4]
        raw_payload = bytes(b[start:start + 4 + length])  # 含长度前缀
        sector_len = ((len(raw_payload) + 4095) // 4096) * 4096
        raw_padded = bytes(b[start:start + sector_len])
        new_padded = raw_padded
        removed = 0
        if comp in (1, 2, 3):
            data = b[start + 5:start + 4 + length]
            try:
                if comp == 2:
                    nbt_bytes = zlib.decompress(data)
                elif comp == 1:
                    import gzip
                    nbt_bytes = gzip.decompress(data)
                else:
                    nbt_bytes = bytes(data)
                f = nbtlib.File.parse(io.BytesIO(nbt_bytes))
            except Exception as ex:
                print("  [skip unparsable chunk]", fp.name, idx, repr(ex)[:80])
                f = None
            if f is not None and "Entities" in f:
                ents = list(f["Entities"])
                keep = [e for e in ents if not stale(e)]
                removed = len(ents) - len(keep)
                if removed:
                    f["Entities"] = nbtlib.List[nbtlib.Compound](keep)
                    buf = io.BytesIO()
                    f.write(buf)
                    new_nbt = buf.getvalue()
                    new_comp = zlib.compress(new_nbt, 6)
                    payload = struct.pack(">I", len(new_comp) + 1) + b"\x02" + new_comp
                    pad = ((len(payload) + 4095) // 4096) * 4096 - len(payload)
                    new_padded = payload + b"\x00" * pad
        if removed:
            grand_removed += removed
            print(f"  {fp.name} chunk {idx}: removed {removed}, kept {len(keep)}")
        chunks.append([idx, ts, new_padded])

    # 重建区域文件
    total_sectors = 2
    loc_table = [0] * 1024
    ts_table = [0] * 1024
    body = bytearray()
    for idx, ts, payload in chunks:
        # 统一 zlib 压缩类型标记保留原样（未修改的块 payload 原样拷贝）
        secs = len(payload) // 4096
        loc_table[idx] = (total_sectors << 8) | secs
        ts_table[idx] = ts
        body += payload
        total_sectors += secs
    out = bytearray(8192)
    for i in range(1024):
        struct.pack_into(">I", out, i * 4, loc_table[i])
        struct.pack_into(">I", out, 4096 + i * 4, ts_table[i])
    out += body
    tmp = fp.with_suffix(".mca.tmp")
    tmp.write_bytes(bytes(out))
    os.replace(tmp, fp)
    print("rewrote", fp.name, "chunks", len(chunks), "size", len(out), "(was", len(b), ")")

print("total removed:", grand_removed)

# 复核
print("\n=== 复核：清理后 boss_arena 剩余实体 ===")
for fp in region_files():
    b = fp.read_bytes()
    for idx in range(1024):
        loc = struct.unpack_from(">I", b, idx * 4)[0]
        off = loc >> 8
        if off == 0:
            continue
        start = off * 4096
        length = struct.unpack_from(">I", b, start)[0]
        comp = b[start + 4]
        data = b[start + 5:start + 4 + length]
        try:
            nbt_bytes = zlib.decompress(data) if comp == 2 else data
            f = nbtlib.File.parse(io.BytesIO(nbt_bytes))
        except Exception:
            continue
        for e in f.get("Entities", []):
            print("  LEFT", fp.name, idx, str(e.get("id", "")), [str(t) for t in e.get("Tags", [])], [round(float(x), 1) for x in e.get("Pos", [])])