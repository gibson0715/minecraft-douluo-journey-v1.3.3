# -*- coding: utf-8 -*-
"""v1.3.1 修复唐门卡顿：离线清理唐门维度重复 NPC 实体（marker / item_display / text_display）。
每类 NPC 实体只保留距离目标坐标最近的一个，其余全部删除；修改前自动备份 entities 目录。
只处理唐门维度 entities/*.mca，不触碰方块、玩家数据与其他维度。"""
import glob
import io
import math
import os
import shutil
import struct
import sys
import time
import zlib
from collections import Counter

import nbtlib

TARGETS = {
    "dugu": (67.0, -16.0, 56.0),
    "keeper": (0.0, -16.0, 18.0),
}
GROUP_TAGS = {
    "dl_story_dugu_garden": "dugu_marker",
    "dl_story_model_dugu_garden": "dugu_model",
    "dl_story_name_dugu_garden": "dugu_name",
    "dl_story_tangmen_keeper": "keeper_marker",
    "dl_story_model_tangmen_keeper": "keeper_model",
    "dl_story_name_tangmen_keeper": "keeper_name",
}
GROUP_TO_TARGET = {
    "dugu_marker": TARGETS["dugu"], "dugu_model": TARGETS["dugu"], "dugu_name": TARGETS["dugu"],
    "keeper_marker": TARGETS["keeper"], "keeper_model": TARGETS["keeper"], "keeper_name": TARGETS["keeper"],
}


def decode_chunk(data, off, ln, comp):
    raw = data[off + 5:off + 4 + ln]
    if comp == 2:
        raw = zlib.decompress(raw)
    elif comp == 1:
        raw = zlib.decompress(raw, 16 + zlib.MAX_WBITS)
    elif comp == 3:
        return raw  # uncompressed
    else:
        raise ValueError(f"unsupported compression {comp}")
    return raw


def encode_payload(nbt_bytes):
    comp = zlib.compress(nbt_bytes, 6)
    return struct.pack(">I", len(comp) + 1) + b"\x02" + comp


def write_region(path, chunks):
    """chunks: dict idx -> (nbt_bytes, timestamp)"""
    out = bytearray(8192)
    order = sorted(chunks.keys())
    for idx in order:
        nbt_bytes, ts = chunks[idx]
        payload = encode_payload(nbt_bytes)
        off = len(out) // 4096
        sectors = (len(payload) + 4095) // 4096
        struct.pack_into(">I", out, idx * 4, (off << 8) | sectors)
        struct.pack_into(">I", out, 4096 + idx * 4, ts & 0xFFFFFFFF)
        out.extend(payload)
        out.extend(b"\x00" * (sectors * 4096 - len(payload)))
    tmp = path + ".v131tmp"
    with open(tmp, "wb") as f:
        f.write(out)
    os.replace(tmp, path)


def clean_world(world_dir, backup_root, label):
    ent_dir = os.path.join(world_dir, "dimensions", "douluo", "tangmen_realm", "entities")
    if not os.path.isdir(ent_dir):
        print(f"[{label}] no entities dir: {ent_dir}")
        return
    if not os.path.isdir(backup_root):
        os.makedirs(backup_root)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    backup = os.path.join(backup_root, f"v131_tangmen_entities_{label}_{stamp}")
    shutil.copytree(ent_dir, backup)
    print(f"[{label}] backup -> {backup}")

    # load all region files / chunks
    regions = {}  # path -> {idx: [nbtlib.File, timestamp, raw_nbt]}
    all_entities = []  # (region_path, idx, entity_idx, nbtlib.Compound, key_tag)
    before = Counter()
    for path in sorted(glob.glob(os.path.join(ent_dir, "*.mca"))):
        with open(path, "rb") as f:
            data = f.read()
        if len(data) < 8192:
            continue
        rchunks = {}
        for idx in range(1024):
            loc = struct.unpack(">I", data[idx * 4:idx * 4 + 4])[0]
            if loc == 0:
                continue
            off = (loc >> 8) * 4096
            if off + 5 > len(data):
                continue
            ln = struct.unpack(">I", data[off:off + 4])[0]
            comp = data[off + 4]
            ts = struct.unpack(">I", data[4096 + idx * 4:4096 + idx * 4 + 4])[0]
            raw = decode_chunk(data, off, ln, comp)
            nbt = nbtlib.File.parse(io.BytesIO(raw))
            rchunks[idx] = [nbt, ts, raw]
            for ei, e in enumerate(nbt.get("Entities", [])):
                tags = [str(t) for t in e.get("Tags", [])]
                for t in tags:
                    if t in GROUP_TAGS:
                        before[t] += 1
                matched = None
                for t in tags:
                    if t in GROUP_TAGS:
                        matched = GROUP_TAGS[t]
                        break
                all_entities.append((path, idx, ei, e, matched))
        if rchunks:
            regions[path] = rchunks

    # select kept: for each group key keep nearest to target
    best = {}  # group key -> (dist2, region, idx, ei)
    for path, idx, ei, e, matched in all_entities:
        if matched is None:
            continue
        target = GROUP_TO_TARGET[matched]
        pos = [float(x) for x in e.get("Pos", [0.0, 0.0, 0.0])]
        d2 = sum((pos[k] - target[k]) ** 2 for k in range(3))
        cur = best.get(matched)
        if cur is None or d2 < cur[0]:
            best[matched] = (d2, path, idx, ei)
    keep = {(v[1], v[2], v[3]) for v in best.values()}
    # 未匹配到重复 NPC 标签的实体（如 dl_tm_decor 装饰模型）一律保留
    for path, idx, ei, e, matched in all_entities:
        if matched is None:
            keep.add((path, idx, ei))
    if len(best) != len(GROUP_TAGS):
        print(f"[{label}] WARNING: only found groups {sorted(best.keys())}")

    removed = 0
    modified_chunks = set()
    for path, rchunks in regions.items():
        for idx, (nbt, ts, raw) in rchunks.items():
            ents = nbt.get("Entities", [])
            if not ents:
                continue
            kept = []
            for ei, e in enumerate(ents):
                if (path, idx, ei) in keep:
                    kept.append(e)
                else:
                    removed += 1
            if len(kept) != len(ents):
                nbt["Entities"] = nbtlib.List(kept)
                modified_chunks.add((path, idx))

    # rewrite modified region files (all chunks in that file re-encoded)
    for path, rchunks in regions.items():
        if not any((path, idx) in modified_chunks for idx in rchunks):
            continue
        out_chunks = {}
        for idx, (nbt, ts, raw) in rchunks.items():
            if (path, idx) in modified_chunks:
                buf = io.BytesIO()
                nbt.write(buf)
                out_chunks[idx] = (buf.getvalue(), ts)
            else:
                # 保留未改区块的原始 NBT 字节，避免无意义重序列化
                out_chunks[idx] = (raw, ts)
        write_region(path, out_chunks)

    # verify
    after = Counter()
    total = 0
    for path in sorted(glob.glob(os.path.join(ent_dir, "*.mca"))):
        with open(path, "rb") as f:
            data = f.read()
        if len(data) < 8192:
            continue
        for idx in range(1024):
            loc = struct.unpack(">I", data[idx * 4:idx * 4 + 4])[0]
            if loc == 0:
                continue
            off = (loc >> 8) * 4096
            ln = struct.unpack(">I", data[off:off + 4])[0]
            comp = data[off + 4]
            raw = decode_chunk(data, off, ln, comp)
            nbt = nbtlib.File.parse(io.BytesIO(raw))
            for e in nbt.get("Entities", []):
                total += 1
                for t in [str(t) for t in e.get("Tags", [])]:
                    if t in GROUP_TAGS:
                        after[t] += 1
    print(f"[{label}] before={sum(before.values())} removed={removed} after_npc={sum(after.values())} total_entities={total}")
    print(f"[{label}] before groups: {dict(before)}")
    print(f"[{label}] after groups:  {dict(after)}")
    ok = all(after[t] == 1 for t in GROUP_TAGS)
    print(f"[{label}] verify per-group==1: {'OK' if ok else 'FAIL'}")
    if not ok:
        print(f"[{label}] backup kept at {backup}; restore manually if needed")
        sys.exit(1)


if __name__ == "__main__":
    backup_root = r"D:\Users\32088\桌面\mc\work_gameplay\backup"
    targets = [
        (r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\saves\斗罗大陆", "profile"),
        (r"D:\Users\32088\桌面\mc\work_gameplay\server_test\world", "server_test"),
    ]
    for world, label in targets:
        if os.path.isdir(world):
            clean_world(world, backup_root, label)
        else:
            print(f"[{label}] missing world: {world}")