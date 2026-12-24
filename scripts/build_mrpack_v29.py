# -*- coding: utf-8 -*-
"""重新打包 V1.20 测试版 mrpack（mod 1.10.0 / v29）：DIST 整个目录作为 overrides。"""
import json
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅V1.20测试版.mrpack"
TMP = OUT.with_suffix(".mrpack.tmp")

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.20-test-v29",
    "name": "渐渐的斗罗之旅V1.20测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.20 测试版（mod 1.10.0）：十魂技完全体——16 武魂全部扩充到 10 个魂技（共 160 个，新增 96 个），第 5~9 魂技需吸收对应第 5~9 魂环，第 10 魂技为九环圆满神技（吸满 9 环解锁）；96 个新魂技各配独立 S 级 3D 精模与专属粒子演出（12 种运动模式 / 18 类元素调色板），方块破坏随槽位 5→10 增大到半径 8.8/深 5；数字键 1~9、0 直放 10 魂技，长按 R 轮盘 10 栏，C 面板 10 行；修复魂环吸收的年份/兽种写入与越级吸收上限（1~3环≤9999年、4~6环≤99999年、7环起不限）、泰坦巨猿/天青牛蟒奖励改为十万年魂环（110,000年带魂兽属性）、其余发环 Boss 魂环带年份与兽种；粒子零分配与 4 tick 节流优化。",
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
        if p.name == "desktop.ini" or p.name.startswith("."):
            continue
        rel = p.relative_to(DIST).as_posix()
        z.write(p, "overrides/" + rel)
        n += 1
        if n % 300 == 0:
            print("packed", n, "files", round(time.time() - t0, 1), "s", flush=True)

TMP.replace(OUT)
print("DONE", OUT, OUT.stat().st_size, "bytes,", n, "override files,", round(time.time() - t0, 1), "s")