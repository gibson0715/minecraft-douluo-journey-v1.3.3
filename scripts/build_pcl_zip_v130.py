# -*- coding: utf-8 -*-
"""生成 PCL2 可直接拖入安装的 MCBBS 格式 v2 整合包 V1.3.0（mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0）。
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
OUT = ROOT / "渐渐的斗罗之旅V1.3.0测试版_PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")

NAME = "渐渐的斗罗之旅V1.3.0测试版"
VERSION = "1.3.0-test-v39"
AUTHOR = "渐渐"
DESC = ("斗罗大陆主题开放世界 RPG 整合包 V1.3.0 测试版（mod 1.17.0 / 数据包 v39 / 资源包 V1.3.0 / "
        "Minecraft 1.20.1 Fabric）。含唐门工坊与唐门秘境、魂骨体系、160 条魂技、13 位梯度加强 Boss、"
        "60 格高斗兽场围墙与 Boss 场地禁飞、金魂币钱包 dl_gold、万宝商会与魂导器阁商城 UI、E 背包魂导器槽位与"
        "五档空间魂导器（20~100 格，1000~5000 金魂币）；2026-12-23 热修：修复魂环生命被动导致血条一直回血回不满，"
        "并完成新一轮卡顿优化。版本号保持 V1.3.0。根目录附《斗罗大陆_V1.3.0完整说明文档.md》。建议分配内存 6~8 GB。")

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
    print("has 1.17.0 jar:", any(x.endswith("mods/douluo-ui-1.17.0.jar") for x in names))
    print("has old jars:", [x for x in names if x.endswith(".jar") and "douluo-ui-" in x and not x.endswith("douluo-ui-1.17.0.jar")])
    print("has V1.3.0 full doc:", any(x.endswith("斗罗大陆_V1.3.0完整说明文档.md") for x in names))
    print("has save:", any(x.endswith("saves/斗罗大陆/level.dat") for x in names))
    base = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/"
    for rel in ["shop/talk_mat_merchant.mcfunction", "boss/arena_wall_start.mcfunction", "ring/passive_tick.mcfunction",
                "global/second_tick.mcfunction", "tangmen/spawn_trial_boss.mcfunction"]:
        print("  has", rel, (base + rel) in names)
    pt_path = base + "ring/passive_tick.mcfunction"
    pt = z.read(pt_path).decode("utf-8") if pt_path in names else ""
    active_hb = [l for l in pt.splitlines() if "health_boost" in l and not l.strip().startswith("#")]
    print("passive_tick active health_boost lines:", len(active_hb))
    st_path = base + "global/second_tick.mcfunction"
    st = z.read(st_path).decode("utf-8") if st_path in names else ""
    print("second_tick has v1304_slow gate:", "#v1304_slow" in st)
    miss = [f["path"] for f in meta["files"] if "overrides/" + f["path"] not in names]
    print("missing overrides:", len(miss), miss[:5])
    jn = "overrides/mods/douluo-ui-1.17.0.jar"
    if jn in names:
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            for cls in ["GrowthManager", "WuhunManager", "MobOverlayRenderer", "SoulBeastManager",
                        "ShopScreen", "SoulToolScreen", "InventoryScreenMixin", "BossBgmManager"]:
                print("  jar has", cls + ":", any(x.endswith(cls + ".class") for x in jnames))