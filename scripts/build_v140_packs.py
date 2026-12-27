# -*- coding: utf-8 -*-
"""V1.4.0 打包：以 V1.3.5-combat-preview.2 完整 mrpack 为基线，替换模组/数据包/说明文档，生成 mrpack 与 PCL ZIP。"""
import json, time, zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
REPO = ROOT / "work_gameplay/git_repo_v133"
BASE = ROOT / "douluo-journey-1.3.5-combat-preview.2-full.mrpack"
OUT_MR = ROOT / "渐渐的斗罗之旅V1.4.1.mrpack"
OUT_PCL = ROOT / "渐渐的斗罗之旅V1.4.1-PCL.zip"
TMP_MR = OUT_MR.with_suffix(".mrpack.tmp")
TMP_PCL = OUT_PCL.with_suffix(".zip.tmp")
JAR = REPO / "mod/build/libs/douluo-ui-1.18.0-motion.140.jar"
DP = REPO / "datapack/douluo_gameplay"
TP = REPO / "datapack/douluo_teleport"
DOCS = REPO / "docs/说明文档"

DESC = (
    "我的世界整合包：渐渐的斗罗之旅 V1.4.1（创作人 渐渐 / 特效与审核 Terence）。"
    "Minecraft 1.20.1 Fabric，模组 douluo-ui-1.18.0-motion.140 / 数据包 V1.4.1 / 资源包 V1.3.3。"
    "V1.4.1：修复 Terence 全面审计发现的突出缺陷（觉醒冷却/海神九考重建范围与三叉戟坐标/42 个地标传送跨维度/魂兽与试炼 Boss 标签同步/武魂武器防吞且崩溃可恢复/战斗场景禁商店无敌等）。"
    "V1.4.0：方案 B 模组层屏蔽 douluo:* 副本维度世界边界伤害（Boss 战场不再入场秒杀）；"
    "新增独立神域维度 douluo:god_realm 与修罗/天使/罗刹/食神/九彩五座神考殿，主线完结+90级+九环+前置后可开启试炼，"
    "五条试炼均有阶段目标与 12000 血试炼首领/五味台/九色莲瓣，通过后继承唯一神位，神赐魂环/第十魂技流程保留；"
    "海神九考指引全部校准九岛链坐标；武魂附体/变身隐藏原版盔甲与手持物修复穿模与第一人称遮挡；"
    "武魂真身豁免空间判定、突进支持台阶/一格落差；40 级御气飞行（骨架姿态+尾迹粒子）；"
    "魂技地形破坏恢复（只有原版群系的主世界野外可破坏，全部斗罗区域与副本维度保护，旧存档自动迁移）；试炼判定 4Hz、全量判定验证与性能优化。"
)

index = {
    "formatVersion": 1,
    "game": "minecraft",
    "versionId": "1.4.1",
    "name": "我的世界整合包：渐渐的斗罗之旅V1.4.1",
    "summary": DESC,
    "files": [],
    "dependencies": {"minecraft": "1.20.1", "fabric-loader": "0.20.1"},
    "overrides": "overrides",
}

t0 = time.time()
n = 0
skip_prefixes = (
    "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/",
    "overrides/saves/斗罗大陆/datapacks/douluo_teleport/",
    "overrides/说明文档/",
)
with zipfile.ZipFile(BASE) as zin, zipfile.ZipFile(TMP_MR, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zout:
    zout.writestr("modrinth.index.json", json.dumps(index, ensure_ascii=False, indent=1).encode("utf-8"))
    for info in zin.infolist():
        name = info.filename
        if name == "modrinth.index.json":
            continue
        if name == "overrides/mods/douluo-ui-1.18.0-motion.135.2.jar":
            continue
        if any(name.startswith(p) for p in skip_prefixes):
            continue
        zout.writestr(info, zin.read(name))
        n += 1
    # 新模组
    zout.write(JAR, "overrides/mods/" + JAR.name)
    n += 1
    # 新数据包
    for p in sorted(DP.rglob("*")):
        if p.is_file():
            zout.write(p, "overrides/saves/斗罗大陆/datapacks/douluo_gameplay/" + p.relative_to(DP).as_posix())
            n += 1
    # 新传送/维度数据包（地标传送 execute in overworld、杀戮之都退出等）
    for p in sorted(TP.rglob("*")):
        if p.is_file():
            zout.write(p, "overrides/saves/斗罗大陆/datapacks/douluo_teleport/" + p.relative_to(TP).as_posix())
            n += 1
    # 新说明文档（说明文档目录 + 魂环引导）
    for p in sorted(DOCS.rglob("*")):
        if p.is_file():
            zout.write(p, "overrides/说明文档/" + p.relative_to(DOCS).as_posix())
            n += 1
    guide = REPO / "docs/魂环引导与吸收.md"
    if guide.exists():
        zout.write(guide, "overrides/说明文档/魂环引导与吸收.md")
        n += 1
TMP_MR.replace(OUT_MR)
print("MRPACK DONE", OUT_MR.name, OUT_MR.stat().st_size, "files", n, round(time.time() - t0, 1), flush=True)

# PCL ZIP：与 mrpack 的 overrides 完全一致，去掉 overrides/ 前缀
t1 = time.time(); m = 0
with zipfile.ZipFile(OUT_MR) as zin, zipfile.ZipFile(TMP_PCL, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as zout:
    for info in zin.infolist():
        name = info.filename
        if not name.startswith("overrides/"):
            continue
        rel = name[len("overrides/"):]
        if not rel or rel.endswith("/"):
            continue
        ni = zipfile.ZipInfo(rel, date_time=info.date_time)
        ni.compress_type = zipfile.ZIP_DEFLATED
        ni.external_attr = info.external_attr
        zout.writestr(ni, zin.read(name), compresslevel=6)
        m += 1
        if m % 500 == 0:
            print("pcl packed", m, round(time.time() - t1, 1), flush=True)
TMP_PCL.replace(OUT_PCL)
print("PCL DONE", OUT_PCL.name, OUT_PCL.stat().st_size, "files", m, round(time.time() - t1, 1), flush=True)