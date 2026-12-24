# -*- coding: utf-8 -*-
"""安装 v29：数据包同步四处 + douluo-ui-1.10.0 模组装到正式实例 / 导出目录 / 测试服（并移除旧 1.9.1）。"""
import shutil
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
MOD_NEW = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.10.0.jar"
MOD_NAME = "douluo-ui-1.10.0.jar"

PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
GEN_WORLD = ROOT / "work_gen6" / "world"
SRV = GAMEPLAY / "server_test"
BACKUP = GAMEPLAY / "backup" / ("pre_v29_" + time.strftime("%Y%m%d_%H%M%S"))
BACKUP.mkdir(parents=True, exist_ok=True)


def log(*a):
    print(*a, flush=True)


def ignore_ds(src, names):
    return [n for n in names if n == "desktop.ini" or n.startswith(".")]


assert MOD_NEW.exists(), MOD_NEW


def sync_dir(src: Path, dst: Path, label: str):
    if dst.exists():
        shutil.copytree(dst, BACKUP / label, dirs_exist_ok=True)
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=ignore_ds)
    log("synced", label, "->", dst)


def put(src: Path, dst: Path, label: str):
    if dst.exists():
        (BACKUP / label).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, BACKUP / label)
        dst.unlink()
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    log("copied", label, "->", dst)


# 1. 数据包（正式存档 / 导出存档 / 生成器世界 / 测试服）
for world_dir, tag in ((PROFILE / "saves" / "斗罗大陆", "profile_save"),
                       (DIST / "saves" / "斗罗大陆", "dist_save"),
                       (GEN_WORLD, "gen_world"),
                       (SRV / "world", "server_test_world")):
    if not world_dir.exists():
        log("skip missing world", world_dir)
        continue
    dp = world_dir / "datapacks"
    sync_dir(DP_GEN, dp / "douluo_gameplay", f"datapack_{tag}_douluo_gameplay")

# 2. 移除旧模组 jar，装 1.10.0（正式实例 / 导出目录 / 测试服）
for mods_dir, tag in ((PROFILE / "mods", "profile"), (DIST / "mods", "dist"), (SRV / "mods", "server_test")):
    if not mods_dir.exists():
        log("skip missing mods dir", mods_dir)
        continue
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name != MOD_NAME and not old.name.endswith("-sources.jar"):
            shutil.copy2(old, BACKUP / f"{tag}_{old.name}")
            old.unlink()
            log("removed old mod", old)
    put(MOD_NEW, mods_dir / MOD_NAME, f"{tag}_{MOD_NAME}")

log("DONE", BACKUP)