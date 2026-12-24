# -*- coding: utf-8 -*-
"""重新打包 V1.20 测试版 mrpack（mod 1.9.1 / v28）：DIST 整个目录作为 overrides。"""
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
    "versionId": "1.20-test-v28",
    "name": "渐渐的斗罗之旅V1.20测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.20 测试版（mod 1.9.1）：魂兽年份个体化——每只魂兽出生时就在物种年份区间内确定自己的年份（如 128 年的百年人面魔蛛、2260 年的千年人面魔蛛），名条与血条直接显示年份与档位，血量/攻击/击杀经验/掉落魂环的年份与档位全部跟着这只魂兽走（掉落不再随机 roll 年份）；物种年份区间跨多个档位（低年份常见、高年份稀少），高年份物种也可能刷出低年份个体用于前三环；保留魂环年份威力加成与越级吸收上限（1~3 环≤9,999 年、4~6 环≤99,999 年、7 环起不限）、16 种魂兽+13 位 Boss 九属性魂环效果、选武魂 UI 与抽奖页、Boss 对话 UI、修炼面板魂环年份、Boss 专属动作与魂技特效、魂环常驻、怪物血条、伤害数字、性能优化。",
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