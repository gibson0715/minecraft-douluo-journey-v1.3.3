# -*- coding: utf-8 -*-
"""生成 PCL2 可直接拖入安装的 MCBBS 格式 v2 整合包 V1.2.8（mod 1.14.0 / 数据包 v37 / 资源包 V1.2.7）。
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
OUT = ROOT / "渐渐的斗罗之旅V1.2.8测试版_PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")

NAME = "渐渐的斗罗之旅V1.2.8测试版"
VERSION = "1.2.8-test-v37"
AUTHOR = "渐渐"
DESC = ("斗罗大陆主题开放世界 RPG 整合包 V1.2.8 测试版（mod 1.14.0 / 数据包 v37 / 资源包 V1.2.7）。"
        "新增左上角小地图下方常驻任务指引 HUD（显示下一步目标、地点、坐标、距离、方向与进度，按 K 显隐）；"
        "FTB 任务书补全《神位传承·海神九考》11 任务章节、杀神领域完全觉醒与魂兽生态分层任务；"
        "保留 V1.2.7 海神九考与海神神位传承（独立维度海神领域、波塞西、九考全流程、海神之心/海神神装四件/全魂环+5万年/永久海神祝福）；"
        "杀戮之都百胜杀神领域（12 格敌人虚弱 I+缓慢 I、自身力量 I+速度 I），击杀唐晨后进化为觉醒杀神领域（16 格虚弱 II、力量 II）；"
        "魂兽生态降密分层（野外与森林外层千年封顶，仅森林核心区生成万年以上高阶魂兽）；"
        "保留 15 位剧情 NPC 与主线《蚀魂暗线》、13 位 Boss 血量×25、饱食度永远满值、性能优化、16 武魂×10 魂技（160 魂技/96 个 3D 精模/方块破坏）、魂环年份与属性体系；"
        "根目录附《斗罗大陆_V1.2.8完整说明文档.md》（任务指引 + 任务书 + 海神九考/杀神领域/魂兽分层 + 160 魂技 + 13 Boss + 全部作弊指令）。建议分配内存 6~8 GB。")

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
    print("has 1.14.0 jar:", any(x.endswith("mods/douluo-ui-1.14.0.jar") for x in names))
    print("has old 1.13.0 jar:", any(x.endswith("mods/douluo-ui-1.13.0.jar") for x in names))
    print("has V1.2.8 full doc:", any(x.endswith("斗罗大陆_V1.2.8完整说明文档.md") for x in names))
    print("has save:", any(x.endswith("saves/斗罗大陆/level.dat") for x in names))
    print("has seagod pass_9:", "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/seagod/pass_9.mcfunction" in names)
    print("has seagod_realm dimension:", "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/dimension/seagod_realm.json" in names)
    print("has FTB seagod chapter:", "overrides/config/ftbquests/quests/chapters/douluo_seagod.snbt" in names)
    print("has Trial9 advancement:", "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/advancements/gameplay/seagod/trial_9.json" in names)
    miss = [f["path"] for f in meta["files"] if "overrides/" + f["path"] not in names]
    print("missing overrides:", len(miss), miss[:5])
    sp = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/storyline/spawn_final_boss.mcfunction"
    if sp in names:
        s = z.read(sp).decode("utf-8")
        print("final boss has Health 500:", "500.0f" in s or "500" in s)
    jn = "overrides/mods/douluo-ui-1.14.0.jar"
    if jn in names:
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            print("jar has ClampedEntityAttributeMixin:", any(x.endswith("ClampedEntityAttributeMixin.class") for x in jnames))
            print("jar has HungerManagerMixin:", any(x.endswith("HungerManagerMixin.class") for x in jnames))
            print("jar has QuestGuideHud:", any(x.endswith("QuestGuideHud.class") for x in jnames))
            print("jar has QuestGuideManager:", any(x.endswith("QuestGuideManager.class") for x in jnames))