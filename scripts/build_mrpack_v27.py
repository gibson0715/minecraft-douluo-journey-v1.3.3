# -*- coding: utf-8 -*-
"""重新打包 V1.20 测试版 mrpack（mod 1.9.0 / v27）：DIST 整个目录作为 overrides。"""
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
    "versionId": "1.20-test-v27",
    "name": "渐渐的斗罗之旅V1.20测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.20 测试版（mod 1.9.0）：魂环年份系统——每枚魂环带具体年份与来源魂兽，年份越高魂技伤害越高（十年+2~4% / 百年+4~8% / 千年+8~16% / 万年+16~30% / 十万年+30~35%），并设定越级吸收上限（1~3 环≤9,999 年、4~6 环≤99,999 年、7 环起不限，越级退回魂环）；魂环属性系统——16 种魂兽与 13 位 Boss 各有属性（毒/力量/冰/雷霆/火/暗影/生命/疾风/精神），魂技命中触发对应效果且年份越高越强，魂技伤害按属性倍率放大；新增选武魂方向 UI 与抽奖 roll 页面、Boss 对话 UI、修炼面板魂环年份展示；修复蛛类魂兽免疫毒导致毒魂环失效、中立魂兽免伤拦截过宽、Boss 奖励魂环缺年份等问题。保留 16 武魂×4 魂技、Boss 专属动作与魂技特效、魂环常驻、G 键收回武魂/魂环、怪物血条、玩家伤害数值、玩家击退怪物、魂技距离加长、UI 化交互、作弊指令大全与性能优化。",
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