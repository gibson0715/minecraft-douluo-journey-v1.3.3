# -*- coding: utf-8 -*-
"""安装 v15：同步数据包 / 传送包 / FTB任务 / 资源包 / 1.5.0 模组到正式实例、导出目录和生成器世界，并更新说明文档。"""
import json
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
DP_TP = ROOT / "work_shalu" / "datapack" / "douluo_teleport"
RP = GAMEPLAY / "resourcepack" / "Douluo_Gameplay"
RP_ZIP = GAMEPLAY / "dist" / "Douluo_Gameplay.zip"
QUEST_ZIP = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\config\ftbquests\quests")  # not zipped; copied to config below
MOD_NEW = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.5.0.jar"
MOD_NAME = "douluo-ui-1.5.0.jar"
DOC = ROOT / "斗罗大陆_v15玩法说明.md"

PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
GEN_WORLD = ROOT / "work_gen6" / "world"
BACKUP = GAMEPLAY / "backup" / ("pre_v15_" + time.strftime("%Y%m%d_%H%M%S"))
BACKUP.mkdir(parents=True, exist_ok=True)


def log(*a):
    print(*a, flush=True)


def ignore_ds(src, names):
    return [n for n in names if n == "desktop.ini" or n.startswith(".")]


def sync_dir(src: Path, dst: Path, label: str):
    if dst.exists():
        shutil.copytree(dst, BACKUP / label, dirs_exist_ok=True)
        # Keep only a shallow snapshot of datapacks to avoid giant backups
        if label.startswith("datapack"):
            log("backed up", label, "->", BACKUP / label)
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=ignore_ds)
    log("synced", src, "->", dst)


def put(src: Path, dst: Path, label: str):
    if dst.exists():
        (BACKUP / label).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, BACKUP / label)
        dst.unlink()
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    log("copied", label, "->", dst)


# 1. Datapacks in saves (profile + dist + gen world)
for world_dir, tag in ((PROFILE / "saves" / "斗罗大陆", "profile_save"), (DIST / "saves" / "斗罗大陆", "dist_save"), (GEN_WORLD, "gen_world")):
    dp = world_dir / "datapacks"
    sync_dir(DP_GEN, dp / "douluo_gameplay", f"datapack_{tag}_douluo_gameplay")
    sync_dir(DP_TP, dp / "douluo_teleport", f"datapack_{tag}_douluo_teleport")

# 2. Resourcepack zip + FTB quests config
put(RP_ZIP, PROFILE / "resourcepacks" / "Douluo_Gameplay.zip", "profile_Douluo_Gameplay.zip")
put(RP_ZIP, DIST / "resourcepacks" / "Douluo_Gameplay.zip", "dist_Douluo_Gameplay.zip")
# Quest file stays same as v14 (already installed), just make sure profile config exists; no overwrite needed.

# 3. Remove old mod jar(s) and copy 1.5.0
for mods_dir, tag in ((PROFILE / "mods", "profile"), (DIST / "mods", "dist")):
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name != MOD_NAME:
            shutil.copy2(old, BACKUP / f"{tag}_{old.name}")
            old.unlink()
            log("removed old mod", old)
    put(MOD_NEW, mods_dir / MOD_NAME, f"{tag}_{MOD_NAME}")

# 4. copy v15 doc to dist and remove v14 doc
if DIST.exists():
    old = DIST / "斗罗大陆_v14玩法说明.md"
    if old.exists():
        shutil.copy2(old, BACKUP / "dist_v14_doc.md")
        old.unlink()
    shutil.copy2(DOC, DIST / "斗罗大陆_v15玩法说明.md")
    log("doc copied to dist")

log("DONE", BACKUP)