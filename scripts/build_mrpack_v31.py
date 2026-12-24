# -*- coding: utf-8 -*-
"""重新打包 V1.20 测试版 mrpack（mod 1.10.0 / v31）：DIST 整个目录作为 overrides。"""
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
    "versionId": "1.20-test-v31",
    "name": "渐渐的斗罗之旅V1.20测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 V1.20 测试版（mod 1.10.0 / 数据包 v30）：十魂技完全体——16 武魂 × 10 魂技（共 160 个，新增 96 个），第 5~9 魂技需吸收对应第 5~9 魂环，第 10 魂技为九环圆满神技；96 个新魂技各配独立 S 级 3D 精模与专属粒子演出，方块破坏随槽位 5→10 增大到半径 8.8/深 5；数字键 1~9、0 直放 10 魂技，长按 R 轮盘 10 栏，C 面板 10 行；v30 修复：按 G 可正常收回武魂与魂环（恢复 dl_wuhun_toggling 标志位，不再收回后瞬间重开）；魂力（蓝条）恢复速度 ×2（1 点/0.5 秒，原 1 点/秒）；并还原 v29 重生成数据包时回退的 v22~v28 修复（修炼 +3/+15、前四魂技伤害射程、16 张魂兽掉落表、移除猎魂令、Boss 清理与魂环越级 2 秒退回等）；魂环吸收年份/兽种写入与越级吸收上限（1~3 环≤9999 年、4~6 环≤99999 年、7 环起不限）、泰坦巨猿/天青牛蟒十万年魂环奖励均保留；粒子零分配与 4 tick 节流优化；v31 魂师面板（C 界面）每个魂技下方新增 1~3 行效果标注：武魂属性、伤害（逐段+合计+灼烧/雷击）、攻击距离/作用范围、突进/击飞/拉拽/腾空后跃、自身加成（等级+秒数+治疗HP+净化）、友方加成（范围治疗/增益/净化）、敌方减益、领域（半径/持续/效果），数据由 160 个魂技函数真实数值解析生成与实战一致；未解锁魂技以暗色预览，面板加宽并随标注行数自适应高度与缩放；同步修正面板修炼提示为 +3/+15。",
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