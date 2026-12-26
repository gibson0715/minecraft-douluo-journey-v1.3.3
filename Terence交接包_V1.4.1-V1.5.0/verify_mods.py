#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验（并按需下载）《渐渐的斗罗之旅》V1.4.1–V1.5.0 所需模组。

本脚本只读取同目录 mod_manifest.json；不包含、不内置任何 jar。
用法（Windows 推荐）：
  python -X utf8 verify_mods.py --check-dist
  python -X utf8 verify_mods.py --dir work_gameplay\\downloads\\v14_mods --download
  python -X utf8 verify_mods.py --dir work_gameplay\\downloads\\v14_mods --groups new_required,new_candidate
  python -X utf8 verify_mods.py --dir 某目录            # 只校验，不下载

规则：
  - --download 只会下载 new_required / new_candidate / new_candidate_optional；
    永不下载 existing_dependency（包内已有）与 do_not_install（禁止安装）。
  - 每个文件校验 大小 + SHA-1 + SHA-512，任一不符即失败，不会覆盖目标文件。
  - 下载先写 .part，校验通过后才原子替换目标文件；失败会保留 .part 供排查但退出码非 0。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "mod_manifest.json"
DEFAULT_DIST = Path(r"D:\Users\32088\桌面\mc\渐渐的斗罗之旅1.10测试版\mods")
DOWNLOAD_GROUPS = {"new_required", "new_candidate", "new_candidate_optional"}
CHECK_GROUPS = DOWNLOAD_GROUPS | {"existing_dependency"}


def sha1_file(p: Path) -> str:
    h = hashlib.sha1()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha512_file(p: Path) -> str:
    h = hashlib.sha512()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_one(p: Path, meta: dict) -> tuple[bool, str]:
    if not p.is_file():
        return False, "MISSING"
    size = p.stat().st_size
    if size != meta["size"]:
        return False, f"SIZE_MISMATCH got={size} expected={meta['size']}"
    if sha1_file(p).lower() != meta["sha1"].lower():
        return False, "SHA1_MISMATCH"
    if sha512_file(p).lower() != meta["sha512"].lower():
        return False, "SHA512_MISMATCH"
    return True, "PASS"


def download_one(meta: dict, dest_dir: Path, timeout: int = 120) -> tuple[bool, str]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / meta["filename"]
    if target.exists():
        ok, msg = verify_one(target, meta)
        if ok:
            return True, "ALREADY_OK"
        print(f"  [WARN] 已存在但校验失败，拒绝覆盖：{target} ({msg})")
        return False, "EXISTING_INVALID"
    part = dest_dir / (meta["filename"] + ".part")
    if part.exists():
        part.unlink()
    req = urllib.request.Request(meta["url"], headers={"User-Agent": "douluo-mod-verifier/1.0"})
    print(f"  [GET] {meta['filename']} ({meta['size']} B)")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, part.open("wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 256)
    except Exception as exc:
        return False, f"DOWNLOAD_FAILED: {exc}"
    ok, msg = verify_one(part, meta)
    if not ok:
        return False, f"DOWNLOADED_BUT_{msg} (part kept: {part})"
    part.replace(target)
    return True, "DOWNLOADED_AND_VERIFIED"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="校验/下载斗罗之旅 V1.4+ 模组（只读清单，不内置 jar）")
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    ap.add_argument("--dir", type=Path, default=HERE / "downloads" / "v14_mods", help="缓存目录（默认脚本目录/downloads/v14_mods）")
    ap.add_argument("--dist", type=Path, default=DEFAULT_DIST, help="--check-dist 使用的 instsance mods 目录")
    ap.add_argument("--check-dist", action="store_true", help="校验 DIST/mods 中已存在的 existing_dependency 与已在包内的文件")
    ap.add_argument("--download", action="store_true", help="下载缺失的新模组并校验（不会下载 existing/do_not_install）")
    ap.add_argument("--groups", default="", help="逗号分隔，过滤 group；例如 new_required,new_candidate")
    ap.add_argument("--only", default="", help="逗号分隔，按 slug 过滤；例如 geckolib")
    args = ap.parse_args()

    if not args.manifest.is_file():
        print(f"[ERROR] 找不到清单：{args.manifest}")
        return 2
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    mods = data.get("mods", [])
    wanted_groups = {x.strip() for x in args.groups.split(",") if x.strip()}
    wanted_slugs = {x.strip() for x in args.only.split(",") if x.strip()}
    if wanted_slugs:
        mods = [m for m in mods if m["slug"] in wanted_slugs]
    elif wanted_groups:
        mods = [m for m in mods if m["group"] in wanted_groups]
    elif args.check_dist:
        mods = [m for m in mods if m["group"] == "existing_dependency"]
    elif args.download:
        mods = [m for m in mods if m["group"] in DOWNLOAD_GROUPS]
    else:
        mods = [m for m in mods if m["group"] in CHECK_GROUPS]

    if not mods:
        print("[ERROR] 过滤后没有条目。")
        return 2

    print(f"清单：{args.manifest}")
    print(f"校验目录：{args.dist if args.check_dist else args.dir}")
    failures = []
    for m in mods:
        group = m["group"]
        if group == "do_not_install":
            print(f"SKIP  [{group}] {m['slug']} | {m['note']}")
            continue
        target = (args.dist if args.check_dist else args.dir) / m["filename"]
        if args.download and not args.check_dist and group in DOWNLOAD_GROUPS:
            ok, msg = download_one(m, args.dir)
        else:
            ok, msg = verify_one(target, m)
        print(f"{'PASS' if ok else 'FAIL'}  [{group}] {m['slug']} {m['filename']} : {msg}")
        if not ok:
            failures.append((m["slug"], msg))

    print("\n=== RESULT:", "ALL_PASS" if not failures else f"FAIL {len(failures)} ===")
    for slug, msg in failures:
        print("  -", slug, msg)
    if args.check_dist:
        print("提示：--check-dist 只验证 existing_dependency；若 DIST 中还有其他历史模组，不在此脚本管辖范围。")
    if not args.download and failures and any("MISSING" in msg for _, msg in failures):
        print("提示：缺少文件可加 --download 让脚本从清单中的 Modrinth 官方 URL 下载后再校验。")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())