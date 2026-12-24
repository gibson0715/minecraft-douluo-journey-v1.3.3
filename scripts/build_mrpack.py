# -*- coding: utf-8 -*-
"""将导出文件夹打包为 Axolotl / Modrinth App 可拖入导入的 .mrpack 整合包。
所有内容（模组、配置、资源包、光影、全新存档）放进 overrides，files 留空，
因此安装时不依赖外网下载，且与测试通过的目录完全一致。"""
import json
import os
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRC = ROOT / "渐渐的斗罗之旅1.10测试版"
OUT = ROOT / "渐渐的斗罗之旅1.10测试版.mrpack"

manifest = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.10-test-v16",
    "name": "渐渐的斗罗之旅1.10测试版",
    "summary": "斗罗大陆主题开放世界 RPG 整合包 v16：修复六翼天使等武魂按 G 变身后自己/别人都看不见（中心湖清理函数误杀 dl_wuhun_model，现模型带 dl_v15 且仅清理远离玩家 6 格的孤儿模型）；主世界中心湖泰坦巨猿/天青牛蟒统一为与 Boss 战场相同的 S 级巨兽模型（CMD 4001/4002、scale 17.5、高约 21 格），读档与靠近自动去重 3 份重复实体并强制校正模型编号，不再显示紫色教皇；修复 Boss 战场：数据包与 1.6.0 模组自动把和平难度恢复为普通（防止魂兽/Boss 被原版清除导致挑战被取消传回主世界），重试上限 4→8，Boss 模型不再每 tick 自转 90°；泰坦巨猿/天青牛蟒改用 magma_cube Size:40（约 20.8 格真实碰撞箱），arena_tick 驱动面向、逼近并造成拍击伤害，其余 11 位 Boss 恢复原生追击 AI，可被正常攻击命中与击杀；保留 v15 的 G 键变身/手持武魂、16 武魂×4 独有魂技、森林 110/极北 50/野外 42 只高密度魂兽生态、26 位常驻 NPC、13 位禁破坏方块 Boss 战场、左侧 10 栏魂技侧边栏、魂环等级上限与玄天功 +5/2 秒、杀戮之都玩法；内置全新存档与 1.6.0 模组，玩法说明含全部斗罗作弊指令及逐条用途。",
    "files": [],
    "dependencies": {
        "minecraft": "1.20.1",
        "fabric-loader": "0.20.1",
    },
    "overrides": "overrides",
}

if OUT.exists():
    OUT.unlink()

count = 0
with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zf:
    zf.writestr("modrinth.index.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    for dirpath, dirnames, filenames in os.walk(SRC):
        dirnames.sort()
        filenames.sort()
        for fn in filenames:
            full = Path(dirpath) / fn
            rel = full.relative_to(SRC).as_posix()
            zf.write(full, "overrides/" + rel)
            count += 1

print("created", OUT, "size_mb", round(OUT.stat().st_size / 1048576, 1), "files", count)