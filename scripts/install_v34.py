# -*- coding: utf-8 -*-
"""v34 安装：同步数据包到四处世界 + 同步 1.11.0 模组 jar 到三处 mods 目录（自动移除旧版 douluo-ui jar，先备份）。"""
import shutil
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
MOD_NEW = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.11.0.jar"
MOD_NAME = "douluo-ui-1.11.0.jar"

PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
GEN_WORLD = ROOT / "work_gen6" / "world"
SRV = GAMEPLAY / "server_test"
BACKUP = GAMEPLAY / "backup" / ("pre_v34_install_" + time.strftime("%Y%m%d_%H%M%S"))


def log(*a):
    print(*a, flush=True)


def ignore_ds(src, names):
    return [n for n in names if n == "desktop.ini" or n.startswith(".")]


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
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    log("copied", label, "->", dst)


assert DP_GEN.exists(), DP_GEN
assert MOD_NEW.exists(), MOD_NEW

for world_dir, tag in ((PROFILE / "saves" / "斗罗大陆", "profile_save"),
                       (DIST / "saves" / "斗罗大陆", "dist_save"),
                       (GEN_WORLD, "gen_world"),
                       (SRV / "world", "server_test_world")):
    if not world_dir.exists():
        log("skip missing world", world_dir)
        continue
    sync_dir(DP_GEN, world_dir / "datapacks" / "douluo_gameplay", f"datapack_{tag}")

for mods_dir, tag in ((PROFILE / "mods", "profile"),
                      (DIST / "mods", "dist"),
                      (SRV / "mods", "server_test")):
    if not mods_dir.exists():
        log("skip missing mods dir", mods_dir)
        continue
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name == MOD_NAME:
            continue
        (BACKUP / f"{tag}_old_jars").mkdir(parents=True, exist_ok=True)
        shutil.copy2(old, BACKUP / f"{tag}_old_jars" / old.name)
        old.unlink()
        log("removed old", old)
    put(MOD_NEW, mods_dir / MOD_NAME, f"{tag}_{MOD_NAME}")

log("DONE backup:", BACKUP)