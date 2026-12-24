# -*- coding: utf-8 -*-
"""V1.2.5 安装：同步 13 Boss ×25 血量数据包到四处世界 + 安装 douluo-ui-1.12.0.jar 到三处 mods（旧版备份移除）。"""
import shutil
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
MOD_NEW = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.12.0.jar"
MOD_NAME = "douluo-ui-1.12.0.jar"

PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
GEN_WORLD = ROOT / "work_gen6" / "world"
SRV = GAMEPLAY / "server_test"
BACKUP = GAMEPLAY / "backup" / ("pre_v125_install_" + time.strftime("%Y%m%d_%H%M%S"))


def log(*a):
    print(*a, flush=True)


def ignore_ds(src, names):
    return [n for n in names if n == "desktop.ini" or n.startswith(".")]


assert MOD_NEW.exists(), MOD_NEW

# 1) 数据包同步（apply_boss_hp25.py 已更新源文件，这里保证四处一致）
for world_dir, tag in ((PROFILE / "saves" / "斗罗大陆", "profile_save"),
                       (DIST / "saves" / "斗罗大陆", "dist_save"),
                       (GEN_WORLD, "gen_world"),
                       (SRV / "world", "server_test_world")):
    dst = world_dir / "datapacks" / "douluo_gameplay"
    assert dst.exists(), dst
    shutil.copytree(dst, BACKUP / f"datapack_{tag}", dirs_exist_ok=True)
    shutil.rmtree(dst)
    shutil.copytree(DP_GEN, dst, ignore=ignore_ds)
    log("synced datapack", tag)

# 2) mods 安装（移除旧 douluo-ui-*.jar）
for mods_dir, tag in ((PROFILE / "mods", "profile"),
                      (DIST / "mods", "dist"),
                      (SRV / "mods", "server_test")):
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name == MOD_NAME:
            continue
        (BACKUP / f"{tag}_old_jars").mkdir(parents=True, exist_ok=True)
        shutil.copy2(old, BACKUP / f"{tag}_old_jars" / old.name)
        old.unlink()
        log("removed old", tag, old.name)
    shutil.copy2(MOD_NEW, mods_dir / MOD_NAME)
    log("installed", tag, MOD_NAME)

log("DONE backup:", BACKUP)