# -*- coding: utf-8 -*-
"""重新打包 V1.2.8 测试版 mrpack（mod 1.14.0 / 数据包 v37 / 资源包 V1.2.7）：DIST 整个目录作为 overrides。"""
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.8测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.2.8-test-v37",
    "name": "渐渐的斗罗之旅V1.2.8测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.8 测试版（mod 1.14.0 / 数据包 v37 / 资源包 V1.2.7）：新增左上角小地图下方常驻任务指引 HUD（显示下一步目标、地点、坐标、距离、方向与进度，按 K 显隐，覆盖新手/主线/海神九考/杀戮之都/终局）；FTB 任务书补全《神位传承·海神九考》11 任务章节、杀神领域完全觉醒与魂兽生态分层任务；数据包 v37 新增 11 个隐藏进度自动判定；保留 V1.2.7 海神九考与海神神位传承、杀神领域、魂兽生态降密分层（野外与森林外层千年封顶，仅核心区万年以上）、15 位剧情 NPC 与主线《蚀魂暗线》、13 位 Boss 血量×25、饱食度常满、性能优化、16 武魂×10 魂技（160 魂技/96 个 3D 精模/方块破坏）、魂环年份与属性体系；附《斗罗大陆_V1.2.8完整说明文档.md》（任务指引 + 任务书 + 海神九考/杀神领域/魂兽分层 + 160 魂技 + 13 Boss + 全部作弊指令）。",
    "files": [],
    "dependencies": {
        "minecraft": "1.20.1",
        "fabric-loader": "0.20.1",
    },
    "overrides": "overrides",
}

t0 = time.time()
n = 0
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
    z.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=1).encode("utf-8"))
    for p in sorted(DIST.rglob("*")):
        if not p.is_file():
            continue
        if p.name == "desktop.ini" or p.name.startswith(".") or p.name.endswith(".bak_title"):
            continue
        rel = p.relative_to(DIST).as_posix()
        z.write(p, "overrides/" + rel)
        n += 1
        if n % 300 == 0:
            print("packed", n, "files", round(time.time() - t0, 1), "s", flush=True)

TMP.replace(OUT)
print("DONE", OUT, OUT.stat().st_size, "bytes,", n, "override files,", round(time.time() - t0, 1), "s")
with zipfile.ZipFile(OUT) as z:
    bad = z.testzip()
    names = z.namelist()
    idx = json.loads(z.read("modrinth.index.json").decode("utf-8"))
    print("testzip:", bad, "entries:", len(names), "versionId:", idx["versionId"], "name:", idx["name"])
    print("has 1.14.0 jar:", any(x.endswith("mods/douluo-ui-1.14.0.jar") for x in names))
    print("has old 1.13.0 jar:", any(x.endswith("mods/douluo-ui-1.13.0.jar") for x in names))
    print("has gameplay doc:", any(x.endswith("斗罗大陆_V1.20玩法说明.md") for x in names))
    print("has V1.2.8 full doc:", any(x.endswith("斗罗大陆_V1.2.8完整说明文档.md") for x in names))
    dp_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta"
    dp = z.read(dp_path).decode("utf-8") if dp_path in names else ""
    print("pack.mcmeta has v37:", "v37" in dp)
    tf = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/storyline/start.mcfunction"
    print("has storyline/start:", tf in names)
    seagod = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/seagod/pass_9.mcfunction"
    print("has seagod pass_9:", seagod in names)
    dim = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/dimension/seagod_realm.json"
    print("has seagod_realm dimension:", dim in names)
    rp = "overrides/resourcepacks/Douluo_Gameplay.zip"
    if rp in names:
        with zipfile.ZipFile(io.BytesIO(z.read(rp))) as rz:
            rnames = rz.namelist()
            print("resourcepack zip entries:", len(rnames), "has CMD7042 model json:",
                  any("item_display_model_7042" in x or "7027" in x for x in rnames))
    print("has FTB seagod chapter:", "overrides/config/ftbquests/quests/chapters/douluo_seagod.snbt" in names)
    print("has Trial1 advancement:", "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/advancements/gameplay/seagod/trial_1.json" in names)
    jn = "overrides/mods/douluo-ui-1.14.0.jar"
    if jn in names:
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            print("jar has ClampedEntityAttributeMixin:", any(x.endswith("ClampedEntityAttributeMixin.class") for x in jnames))
            print("jar has HungerManagerMixin:", any(x.endswith("HungerManagerMixin.class") for x in jnames))
            print("jar has QuestGuideHud:", any(x.endswith("QuestGuideHud.class") for x in jnames))
            print("jar has QuestGuideManager:", any(x.endswith("QuestGuideManager.class") for x in jnames))