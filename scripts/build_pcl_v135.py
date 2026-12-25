# -*- coding: utf-8 -*-
"""V1.3.5 PCL ZIP 打包：校验 mrpack 内容后，把 DIST 全量打成可直接拖入 PCL 的 zip。"""
import hashlib
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
MR = ROOT / "渐渐的斗罗之旅V1.3.5测试版.mrpack"
OUT = ROOT / "渐渐的斗罗之旅V1.3.5测试版-PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")
JAR_REL = "overrides/mods/douluo-ui-1.18.0.jar"
JAR_SHA = "8d534bdf900af1012be4964f9d16156e02e52f917c31c6065f43f5b09aa4d648"


def sha256_stream(f, limit=None):
    h = hashlib.sha256()
    left = limit
    while True:
        if left is not None and left <= 0:
            break
        chunk = f.read(1 << 20 if left is None else min(1 << 20, left))
        if not chunk:
            break
        h.update(chunk)
        if left is not None:
            left -= len(chunk)
    return h.hexdigest()


with zipfile.ZipFile(MR) as z:
    names = set(z.namelist())
    required = [
        JAR_REL,
        "overrides/mods/player-animation-lib-fabric-1.0.2-rc1+1.20.jar",
        "overrides/mods/combatroll-fabric-1.3.3+1.20.1.jar",
        "overrides/resourcepacks/Douluo_Motion.zip",
        "overrides/说明文档/README.md",
        "overrides/说明文档/01_玩家手册_V1.3.5.md",
        "overrides/说明文档/02_武魂与魂技资料.md",
        "overrides/说明文档/03_Boss机制资料.md",
        "overrides/说明文档/04_作弊指令与测试命令.md",
        "overrides/说明文档/05_开发维护与验证.md",
        "overrides/说明文档/版本记录/V1.3.5.md",
        "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta",
    ]
    for req in required:
        ok = req in names
        print("HAS" if ok else "MISSING", req)
        assert ok, req
    assert "overrides/斗罗大陆_V1.3.4完整说明文档.md" not in names, "old merged doc leaked into mrpack"
    idx = json.loads(z.read("modrinth.index.json"))
    print("index:", idx["versionId"], idx["name"])
    assert idx["versionId"] == "1.3.5"
    with z.open(JAR_REL) as jf:
        jsha = sha256_stream(jf)
    print("mrpack jar sha:", jsha)
    assert jsha == JAR_SHA, jsha

t0 = time.time()
n = 0
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
    for p in sorted(DIST.rglob("*")):
        if not p.is_file():
            continue
        if p.name == "desktop.ini" or p.name.startswith(".") or p.name.endswith(".bak_title"):
            continue
        z.write(p, p.relative_to(DIST).as_posix())
        n += 1
        if n % 500 == 0:
            print("packed", n, round(time.time() - t0, 1), flush=True)
TMP.replace(OUT)
print("PCL DONE", OUT.name, OUT.stat().st_size, "files", n, round(time.time() - t0, 1))