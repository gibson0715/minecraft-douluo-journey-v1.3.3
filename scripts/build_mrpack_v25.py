# -*- coding: utf-8 -*-
"""重新打包 V1.20 测试版 mrpack（mod 1.8.8）：DIST 整个目录作为 overrides。"""
import json
import os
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
    "versionId": "1.20-test-v25",
    "name": "渐渐的斗罗之旅V1.20测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.20 测试版（mod 1.8.8）：伤害数字改为屏幕右侧空白处纵向播报；修复天青牛蟒战场出现泰坦巨猿残影（Boss 载体不再分裂）；修复「斗罗大陆」预生成存档因高度图异常导致全图刷不出魂兽，并改为自上而下扫描树冠下真实地面；魂兽密度调为正常偏多（森林 96 格约 68 只 / 野外约 26 只，森林 16 种含 11 种森林专属）；删除猎魂令给魂兽挂发光的隐藏设定，魂兽在全图自然刷新、正常可见；修复发光效果把隐形载体渲染成一圈原版生物透明轮廓（魂技发光排除魂兽载体 + 模组每 2 tick 清除载体发光）；保留 16 武魂×4 魂技、Boss 专属动作与魂技特效、魂环常驻、G 键收回武魂/魂环、怪物血条、玩家伤害数值、玩家击退怪物、魂技距离加长、UI 化交互、作弊指令大全与性能优化。",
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
        if n % 200 == 0:
            print("packed", n, "files", round(time.time() - t0, 1), "s", flush=True)

TMP.replace(OUT)
print("DONE", OUT, OUT.stat().st_size, "bytes,", n, "override files,", round(time.time() - t0, 1), "s")