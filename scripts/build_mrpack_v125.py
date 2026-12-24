# -*- coding: utf-8 -*-
"""重新打包 V1.2.5 测试版 mrpack（mod 1.12.0 / 数据包 v34 / Boss 血量 ×25）：DIST 整个目录作为 overrides。"""
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.2.5测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.2.5-test-v34",
    "name": "渐渐的斗罗之旅V1.2.5测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.5 测试版（mod 1.12.0 / 数据包 v34）：13 位 Boss 血量全部提升至原先的 25 倍（泰坦巨猿 8500、天青牛蟒 9000、冰碧帝皇蝎 11500、深海魔鲸王 14000、胡列娜 7000、邪月 7500、焱 6500、古榕 13000、唐昊 18000、波塞西 21500、唐晨 27500、唐三 10500、比比东 23000），新增 ClampedEntityAttributeMixin 将原版 generic.max_health 上限 1024 放宽至 65536；保留 v34 饱食度常满与性能优化、v33 十重魂技重平衡、v32.2 落日对决主题主界面、v32 魂师面板/魂技详情/荣耀封号、v29 十魂技完全体（160 魂技 / 96 个 3D 精模 / 方块破坏）、魂环年份与属性体系、魂兽生态等全部内容；整合包新增《斗罗大陆_V1.2.5完整说明文档.md》（16 武魂 × 10 魂技全部 160 条说明、13 位 Boss 当前血量与魂技说明、全部作弊指令）。",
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
    print("has full doc:", any(x.endswith("斗罗大陆_V1.2.5完整说明文档.md") for x in names))
    dp_path = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/pack.mcmeta"
    dp = z.read(dp_path).decode("utf-8") if dp_path in names else ""
    print("pack.mcmeta has boss x25:", "Boss 血量" in dp or "×25" in dp)
    tf = "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/data/douluo/functions/gameplay/boss/spawn_tang_chen.mcfunction"
    if tf in names:
        s = z.read(tf).decode("utf-8")
        print("tang_chen spawn has 27500:", "27500" in s)
    import io
    jn = "overrides/mods/douluo-ui-1.12.0.jar"
    if jn in names:
        with zipfile.ZipFile(io.BytesIO(z.read(jn))) as jz:
            jnames = jz.namelist()
            print("jar has ClampedEntityAttributeMixin:", any(x.endswith("ClampedEntityAttributeMixin.class") for x in jnames))
            print("jar has HungerManagerMixin:", any(x.endswith("HungerManagerMixin.class") for x in jnames))