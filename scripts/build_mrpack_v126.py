# -*- coding: utf-8 -*-
"""重新打包 V1.2.6 测试版 mrpack（mod 1.12.0 / 数据包 v35 / 资源包 V1.2.6）：DIST 整个目录作为 overrides。"""
import io
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.6测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.2.6-test-v35",
    "name": "渐渐的斗罗之旅V1.2.6测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.6 测试版（mod 1.12.0 / 数据包 v35 / 资源包 V1.2.6）：新增 15 位常驻 3D 剧情 NPC 与五章大型主线《蚀魂暗线》（永久分支 + 4 种结局），终章 Boss 蚀魂化身·夜溟（HP 500）；杀戮之都酒馆「血腥玛丽」改为 1 枚金魂币兑换并修复 1.20.1 酒馆告示牌；保留 13 位 Boss 血量 ×25、饱食度永远满值、性能优化、16 武魂 × 10 魂技（160 魂技 / 96 个 3D 精模 / 方块破坏）、魂环年份与属性体系、魂兽生态等全部内容；新增《斗罗大陆_V1.2.6完整说明文档.md》（主线流程与 15 位 NPC、160 魂技说明、13 Boss 血量魂技、10 页全部作弊指令）。",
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
    print("has 1.12.0 jar:", any(x.endswith("mods/douluo-ui-1.12.0.jar") for x in names))
    print("has old 1.11.0 jar:", any(x.endswith("mods/douluo-ui-1.11.0.jar") for x in names))
    print("has gameplay doc:", any(x.endswith("斗罗大陆_V1.20玩法说明.md") for x in names))
    print("has V1.2.6 full doc:", any(x.endswith("斗罗大陆_V1.2.6完整说明文档.md") for x in names))
    dp_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta"
    dp = z.read(dp_path).decode("utf-8") if dp_path in names else ""
    print("pack.mcmeta has v35/storyline:", ("v35" in dp) or ("蚀魂暗线" in dp))
    tf = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/storyline/start.mcfunction"
    print("has storyline/start:", tf in names)
    npc = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/story/ensure_story_shalu_spy.mcfunction"
    print("has 15th NPC shalu_spy:", npc in names)
    rp = "overrides/resourcepacks/Douluo_Gameplay.zip"
    if rp in names:
        with zipfile.ZipFile(io.BytesIO(z.read(rp))) as rz:
            rnames = rz.namelist()
            print("resourcepack zip entries:", len(rnames), "has CMD7042 model json:",
                  any("item_display_model_7042" in x or "7027" in x for x in rnames))
    jn = "overrides/mods/douluo-ui-1.12.0.jar"
    if jn in names:
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            print("jar has ClampedEntityAttributeMixin:", any(x.endswith("ClampedEntityAttributeMixin.class") for x in jnames))
            print("jar has HungerManagerMixin:", any(x.endswith("HungerManagerMixin.class") for x in jnames))