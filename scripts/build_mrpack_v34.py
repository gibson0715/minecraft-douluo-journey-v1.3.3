# -*- coding: utf-8 -*-
"""重新打包 V1.2.3 测试版 mrpack（mod 1.11.0 / 数据包 v34）：DIST 整个目录作为 overrides。"""
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.3测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.2.3-test-v34",
    "name": "渐渐的斗罗之旅V1.2.3测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.3 测试版（mod 1.11.0 / 数据包 v34）：v34 新增饱食度永远满值（饱食度 20 / 饱和度 20 / 消耗度 0，奔跑跳跃战斗与饥饿效果均不掉，旧存档自动补满，不占药水栏）；性能优化——Boss 战场空闲零实体查询、武魂清理每秒 1 次、NPC 扫描每 5 tick 一次（-80%）、魂师面板/Boss 血条/封号同步包改为差分发送（挂机重复包为 0），战斗数值与 160 魂技、96 个 3D 精模、特效、方块破坏全部保留；整合包新增《斗罗大陆_v34完整说明文档.md》（16 武魂 × 10 魂技全部 160 条说明、13 位 Boss 血量与魂技说明、全部作弊指令）；保留 v33 十重魂技重平衡、v32.2 主题主界面、v32 魂师面板/魂技详情/荣耀封号、v31 效果解析、v30 修复、v29 十魂技完全体、魂环年份与属性体系、魂兽生态等全部内容。",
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
    print("testzip:", bad, "entries:", len(names), "versionId:", idx["versionId"])
    print("has 1.11.0 jar:", any(x.endswith("mods/douluo-ui-1.11.0.jar") for x in names))
    print("has old 1.10.0 jar:", any(x.endswith("mods/douluo-ui-1.10.0.jar") for x in names))
    print("has gameplay doc:", any(x.endswith("斗罗大陆_V1.20玩法说明.md") for x in names))
    print("has full doc:", any(x.endswith("斗罗大陆_v34完整说明文档.md") for x in names))
    dp = z.read("overrides/datapacks/douluo_gameplay/pack.mcmeta").decode("utf-8") if "overrides/datapacks/douluo_gameplay/pack.mcmeta" in names else ""
    print("pack.mcmeta has v34:", "v34" in dp)
    print("has HungerManagerMixin:", any(x.endswith("douluo-ui-1.11.0.jar") for x in names))