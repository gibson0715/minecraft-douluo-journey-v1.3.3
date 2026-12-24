# -*- coding: utf-8 -*-
"""安装 v21：资源包 zip → 数据包 / 资源包 / 1.8.3 模组同步到正式实例、导出目录、生成器世界与测试服。
不打包 mrpack（用户满意前暂停）。"""
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
RP = GAMEPLAY / "resourcepack" / "Douluo_Gameplay"
RP_ZIP = GAMEPLAY / "dist" / "Douluo_Gameplay.zip"
MOD_NEW = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.8.3.jar"
MOD_NAME = "douluo-ui-1.8.3.jar"

PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
GEN_WORLD = ROOT / "work_gen6" / "world"
SRV = GAMEPLAY / "server_test"
BACKUP = GAMEPLAY / "backup" / ("pre_v21_" + time.strftime("%Y%m%d_%H%M%S"))
BACKUP.mkdir(parents=True, exist_ok=True)


def log(*a):
    print(*a, flush=True)


def ignore_ds(src, names):
    return [n for n in names if n == "desktop.ini" or n.startswith(".")]


assert MOD_NEW.exists(), MOD_NEW

# 0. 资源包 zip（根 = pack.mcmeta + assets/...）
if RP_ZIP.exists():
    shutil.copy2(RP_ZIP, BACKUP / "old_Douluo_Gameplay.zip")
RP_ZIP.parent.mkdir(parents=True, exist_ok=True)
tmp_zip = RP_ZIP.with_suffix(".zip.tmp")
n = 0
with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(RP.iterdir()):
        if p.is_file() and p.name != "desktop.ini":
            z.write(p, p.name)
            n += 1
    for sub in ("assets",):
        base = RP / sub
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != "desktop.ini" and not p.name.startswith("."):
                z.write(p, f"{sub}/{p.relative_to(base).as_posix()}")
                n += 1
tmp_zip.replace(RP_ZIP)
log("zip built", RP_ZIP, RP_ZIP.stat().st_size, "bytes,", n, "files")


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

# 2. 资源包 zip
put(RP_ZIP, PROFILE / "resourcepacks" / "Douluo_Gameplay.zip", "profile_Douluo_Gameplay.zip")
put(RP_ZIP, DIST / "resourcepacks" / "Douluo_Gameplay.zip", "dist_Douluo_Gameplay.zip")
put(RP_ZIP, SRV / "Douluo_Gameplay.zip", "server_test_Douluo_Gameplay.zip")

# 3. 移除旧模组 jar，装 1.8.3（正式实例 / 导出目录 / 测试服）
for mods_dir, tag in ((PROFILE / "mods", "profile"), (DIST / "mods", "dist"), (SRV / "mods", "server_test")):
    if not mods_dir.exists():
        log("skip missing mods dir", mods_dir)
        continue
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name != MOD_NAME:
            shutil.copy2(old, BACKUP / f"{tag}_{old.name}")
            old.unlink()
            log("removed old mod", old)
    put(MOD_NEW, mods_dir / MOD_NAME, f"{tag}_{MOD_NAME}")

log("DONE", BACKUP)

