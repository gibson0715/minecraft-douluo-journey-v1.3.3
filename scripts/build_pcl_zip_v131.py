# -*- coding: utf-8 -*-
"""生成 PCL2 可直接拖入安装的 MCBBS 格式 v2 整合包 V1.3.1（mod 1.17.1 / 数据包 v40 / 资源包 V1.3.1）。
根目录：mcbbs.packmeta + manifest.json + overrides/（DIST 全部内容）。
"""
import hashlib
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.3.1测试版_PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")

NAME = "渐渐的斗罗之旅V1.3.1测试版"
VERSION = "1.3.1-test-v40"
AUTHOR = "渐渐"
DESC = ("斗罗大陆主题开放世界 RPG 整合包 V1.3.1 测试版（mod 1.17.1 / 数据包 v40 / 资源包 V1.3.1 / Minecraft 1.20.1 Fabric）。"
        "V1.3.1 修复进入唐门极其卡顿（清理唐门 1874 个重复 NPC 实体、NPC 自愈仅玩家在 48 格内每 5 秒执行、"
        "禁用 v1.7 遗留的启动 25 区块强制加载/卸载迁移，首次/二次进唐门零 Can't keep up）、修复 40 级魂宗离开禁飞区不能恢复飞行、"
        "魂骨技改为长按 B 呼出侧栏+滚轮选择+松开释放并覆盖任务指引。保留唐门工坊与秘境、魂骨、160 魂技、13 Boss、"
        "60 格高斗兽场围墙、金币栏、商城 UI 与五档魂导器槽位。根目录附《斗罗大陆_V1.3.1完整说明文档.md》。建议分配内存 6~8 GB。")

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
    if i % 400 == 0:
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
        if i % 400 == 0:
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
    jars = [x for x in names if x.endswith(".jar") and "douluo-ui-" in x]
    print("douluo jars:", jars)
    assert jars == ["overrides/mods/douluo-ui-1.17.1.jar"], jars
    fd = "overrides/斗罗大陆_V1.3.1完整说明文档.md"
    print("has V1.3.1 full doc:", fd in names)
    assert fd in names
    assert "overrides/saves/斗罗大陆/level.dat" in names
    base = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/"
    ld = z.read(base + "load.mcfunction").decode("utf-8")
    assert "#v17_dedupe dl_tick 1000" in ld
    miss = [f["path"] for f in meta["files"] if "overrides/" + f["path"] not in names]
    print("missing overrides:", len(miss), miss[:5])
    assert not miss
    with zipfile.ZipFile(io.BytesIO(z.read("overrides/mods/douluo-ui-1.17.1.jar"))) as jz:
        jn = jz.namelist()
        for cls in ["GrowthManager", "SoulBoneManager", "DouluoUiMod"]:
            print("  jar has", cls + ":", any(x.endswith(cls + ".class") for x in jn))
            assert any(x.endswith(cls + ".class") for x in jn)
print("old V1.3.0 PCL kept:", (ROOT / "渐渐的斗罗之旅V1.3.0测试版_PCL.zip").exists())