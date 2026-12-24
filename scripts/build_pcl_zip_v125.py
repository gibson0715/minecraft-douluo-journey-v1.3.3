# -*- coding: utf-8 -*-
"""生成 PCL2 可直接拖入安装的 MCBBS 格式 v2 整合包（mod 1.12.0 / 数据包 v34 / Boss 血量 ×25）。
根目录：mcbbs.packmeta + manifest.json + overrides/（DIST 全部内容）。
"""
import hashlib
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.5测试版_PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")

NAME = "渐渐的斗罗之旅V1.2.5测试版"
VERSION = "1.2.5-test-v34"
AUTHOR = "渐渐"
DESC = ("斗罗大陆主题开放世界 RPG 整合包 V1.2.5 测试版（mod 1.12.0 / 数据包 v34）。"
        "13 位 Boss 血量全部提升至原先的 25 倍（泰坦巨猿 8500、天青牛蟒 9000、冰碧帝皇蝎 11500、深海魔鲸王 14000、胡列娜 7000、邪月 7500、焱 6500、古榕 13000、唐昊 18000、波塞西 21500、唐晨 27500、唐三 10500、比比东 23000）；"
        "新增 ClampedEntityAttributeMixin 将原版 generic.max_health 上限 1024 放宽至 65536；"
        "保留饱食度永远满值、性能优化、十重魂技重平衡（160 魂技 / 96 个 3D 精模 / 方块破坏）、魂环年份与属性体系、魂兽生态与主线剧情；"
        "根目录附《斗罗大陆_V1.2.5完整说明文档.md》（160 魂技说明 + 13 Boss 血量魂技 + 作弊指令）。建议分配内存 6~8 GB。")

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
    print("has 1.12.0 jar:", any(x.endswith("mods/douluo-ui-1.12.0.jar") for x in names))
    print("has old 1.11.0 jar:", any(x.endswith("mods/douluo-ui-1.11.0.jar") for x in names))
    print("has full doc:", any(x.endswith("斗罗大陆_V1.2.5完整说明文档.md") for x in names))
    print("has save:", any(x.endswith("saves/斗罗大陆/level.dat") for x in names))
    miss = [f["path"] for f in meta["files"] if "overrides/" + f["path"] not in names]
    print("missing overrides:", len(miss), miss[:5])
    # 校验压缩包内数据包 Boss 血量为 25 倍目标值
    mcs = [f for f in meta["files"] if f["path"].endswith("data/douluo/functions/gameplay/boss/spawn_tang_chen.mcfunction")]
    if mcs:
        s = z.read("overrides/" + mcs[0]["path"]).decode("utf-8")
        print("tang_chen spawn has 27500:", "27500" in s)
    jn = "overrides/mods/douluo-ui-1.12.0.jar"
    if jn in names:
        import io
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            print("jar has ClampedEntityAttributeMixin:", any(x.endswith("ClampedEntityAttributeMixin.class") for x in jnames))
            print("jar has HungerManagerMixin:", any(x.endswith("HungerManagerMixin.class") for x in jnames))