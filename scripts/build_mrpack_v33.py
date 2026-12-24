# -*- coding: utf-8 -*-
"""重新打包 V1.2.3 测试版 mrpack（mod 1.10.0 / v33 十重魂技重平衡）：DIST 整个目录作为 overrides。"""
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
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.2.3 测试版（mod 1.10.0 / 数据包 v33）：v33 十重魂技强度曲线重平衡——16 武魂 × 10 槽位 160 个魂技全部按槽位抬升，最高单段伤害随槽位递增且第 10 魂技为各武魂最高，控制/增益/减益/领域/位移/治疗同步增强，保留各武魂定位与特色；修正 1.20.1 受击无敌帧导致的多段伤害虚标，C 面板与魂技详情弹窗改为显示「单次命中最高一段」，与实战单目标伤害一致；魂技蓝耗与冷却保持不变；保留 v32.2 斗罗大陆「落日对决」主题主界面资源包、v32 魂师面板/魂技详情弹窗/荣耀封号体系、v31 魂技效果解析、v30 修复、v29 十魂技完全体（160 魂技 / 96 个 S 级 3D 精模 / 方块破坏）、魂环年份与属性体系、十环吸收上限与魂兽生态等全部内容。",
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
    print("has jar:", any(x.endswith("mods/douluo-ui-1.10.0.jar") for x in names))
    print("has doc:", any(x.endswith("斗罗大陆_V1.20玩法说明.md") for x in names))