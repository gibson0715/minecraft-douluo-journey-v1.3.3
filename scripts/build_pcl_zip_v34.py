# -*- coding: utf-8 -*-
"""生成 PCL2 可直接拖入安装的 MCBBS 格式 v2 整合包（mod 1.11.0 / 数据包 v34）。
根目录：mcbbs.packmeta + manifest.json + overrides/（DIST 全部内容）。
"""
import hashlib
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.3测试版_PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")

NAME = "渐渐的斗罗之旅V1.2.3测试版"
VERSION = "1.2.3-test-v34"
AUTHOR = "渐渐"
DESC = ("斗罗大陆主题开放世界 RPG 整合包 V1.2.3 测试版（mod 1.11.0 / 数据包 v34）。"
        "饱食度永远满值；性能优化（Boss 战场空闲零实体查询、武魂清理每秒 1 次、NPC 扫描每 5 tick 一次、同步包差分缓存）；"
        "包含 v33 十重魂技重平衡、v32.2 落日对决主题主界面、v32 魂师面板/魂技详情/荣耀封号、v31 效果解析、"
        "v29 十魂技完全体（160 魂技 / 96 个 3D 精模 / 方块破坏）、魂环年份与属性体系、魂兽生态、13 位 Boss 与主线剧情；"
        "根目录附《斗罗大陆_v34完整说明文档.md》（160 魂技说明 + 13 Boss 血量魂技 + 作弊指令）。建议分配内存 6~8 GB。")

addons = [
    {"id": "game", "version": "1.20.1"},
    {"id": "fabric", "version": "0.20.1"},
]

def sha1_of(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

t0 = time.time()
entries = []
for p in sorted(DIST.rglob("*")):
    if not p.is_file():
        continue
    if p.name == "desktop.ini" or p.name.startswith(".") or p.name.endswith(".bak_title"):
        continue
    entries.append(p)
print("files:", len(entries), flush=True)

file_list = []
for i, p in enumerate(entries, 1):
    rel = p.relative_to(DIST).as_posix()
    file_list.append({"path": rel, "hash": sha1_of(p), "force": True, "type": "addon"})
    if i % 300 == 0:
        print("hashed", i, round(time.time() - t0, 1), "s", flush=True)

packmeta = {
    "manifestType": "minecraftModpack",
    "manifestVersion": 2,
    "name": NAME,
    "version": VERSION,
    "author": AUTHOR,
    "description": DESC,
    "fileApi": "",
    "url": "",
    "forceUpdate": False,
    "origin": [],
    "addons": addons,
    "libraries": [],
    "files": file_list,
    "settings": {"install_mods": True, "install_resourcepack": True},
    "launchInfo": {"minMemory": 4096, "launchArgument": [], "javaArgument": []},
}
manifest = {
    "manifestType": "minecraftModpack",
    "manifestVersion": 1,
    "name": NAME,
    "version": VERSION,
    "author": AUTHOR,
    "overrides": "overrides",
    "minecraft": {
        "version": "1.20.1",
        "modLoaders": [{"id": "fabric-0.20.1", "primary": True}],
    },
    "files": [],
}

with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
    z.writestr("mcbbs.packmeta", json.dumps(packmeta, ensure_ascii=False, indent=1).encode("utf-8"))
    z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1).encode("utf-8"))
    for i, p in enumerate(entries, 1):
        rel = p.relative_to(DIST).as_posix()
        z.write(p, "overrides/" + rel)
        if i % 300 == 0:
            print("packed", i, round(time.time() - t0, 1), "s", flush=True)

TMP.replace(OUT)
print("DONE", OUT, OUT.stat().st_size, "bytes,", len(entries), "override files,", round(time.time() - t0, 1), "s")

with zipfile.ZipFile(OUT) as z:
    names = z.namelist()
    print("testzip:", z.testzip(), "entries:", len(names))
    meta = json.loads(z.read("mcbbs.packmeta").decode("utf-8"))
    man = json.loads(z.read("manifest.json").decode("utf-8"))
    print("mcbbs:", meta["manifestVersion"], meta["version"], meta["addons"], "files:", len(meta["files"]))
    print("manifest:", man["version"], man["minecraft"])
    print("has 1.11.0 jar:", any(x.endswith("mods/douluo-ui-1.11.0.jar") for x in names))
    print("has old 1.10.0 jar:", any(x.endswith("mods/douluo-ui-1.10.0.jar") for x in names))
    print("has full doc:", any(x.endswith("斗罗大陆_v34完整说明文档.md") for x in names))
    print("has save:", any(x.endswith("saves/斗罗大陆/level.dat") for x in names))
    miss = [f["path"] for f in meta["files"] if "overrides/" + f["path"] not in names]
    print("missing overrides:", len(miss), miss[:5])