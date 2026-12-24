# -*- coding: utf-8 -*-
"""V1.2.7 / v36 同步：数据包 + 资源包 + mod 1.13.0 + 杀戮之都 tick 修复 到所有活跃位置，并备份旧文件。"""
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
DP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
RP_SRC = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
JAR_SRC = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.13.0.jar"
SHALU_TICK_SRC = ROOT / "work_shalu" / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "tick.mcfunction"
SHALU_SETUP_SRC = ROOT / "work_shalu" / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction"

TS = time.strftime("%Y%m%d_%H%M%S")
BAK = ROOT / "work_gameplay" / "backup" / f"pre_v127_sync_{TS}"
BAK.mkdir(parents=True, exist_ok=True)


def build_zip(src: Path, out_zip: Path):
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_zip.with_suffix(".zip.tmp")
    if tmp.exists():
        tmp.unlink()
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(src.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(src).as_posix())
    tmp.replace(out_zip)
    print("ZIP:", out_zip, out_zip.stat().st_size)


def sync_dp(target: Path, label: str):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.copytree(target, BAK / label / "douluo_gameplay", dirs_exist_ok=True)
        shutil.rmtree(target)
    shutil.copytree(DP_SRC, target)
    print("DP ->", label, target)


def sync_rp(target_zip: Path, label: str):
    if target_zip.exists():
        (BAK / label).mkdir(parents=True, exist_ok=True)
        shutil.copy2(target_zip, BAK / label / target_zip.name)
    build_zip(RP_SRC, target_zip)


def sync_file(src: Path, target: Path, label: str):
    if not src.exists():
        print("SKIP missing src:", src)
        return
    if target.exists():
        (BAK / label).mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(target, BAK / label / target.name)
        except Exception:
            pass
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
    print("FILE ->", target)


def sync_jar(mods_dir: Path, label: str):
    if not mods_dir.exists():
        print("SKIP no mods dir:", mods_dir)
        return
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name != JAR_SRC.name:
            (BAK / label / "mods").mkdir(parents=True, exist_ok=True)
            shutil.copy2(old, BAK / label / "mods" / old.name)
            old.unlink()
            print("REMOVED old jar:", old)
    dst = mods_dir / JAR_SRC.name
    if dst.exists():
        (BAK / label / "mods").mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, BAK / label / "mods" / dst.name)
    shutil.copy2(JAR_SRC, dst)
    print("JAR ->", dst, dst.stat().st_size)


def main():
    assert JAR_SRC.exists(), JAR_SRC
    assert SHALU_TICK_SRC.exists(), SHALU_TICK_SRC
    print("BACKUP:", BAK)
    targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay",
         PROFILE / "resourcepacks" / "Douluo_Gameplay.zip"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay",
         DIST / "resourcepacks" / "Douluo_Gameplay.zip"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "world" / "datapacks" / "douluo_gameplay",
         ROOT / "work_gameplay" / "server_test" / "Douluo_Gameplay.zip"),
        ("gen6_world", ROOT / "work_gen6" / "world" / "datapacks" / "douluo_gameplay",
         ROOT / "work_gen6" / "world" / "resourcepacks" / "Douluo_Gameplay.zip"),
    ]
    for label, dp_target, rp_target in targets:
        sync_dp(dp_target, label)
        sync_rp(rp_target, label)

    sync_rp(ROOT / "work_gameplay" / "dist" / "Douluo_Gameplay.zip", "work_dist")

    # mod 1.13.0：正式实例 / DIST / server_test
    for label, mods in [
        ("profile_save", PROFILE / "mods"),
        ("dist_save", DIST / "mods"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "mods"),
    ]:
        sync_jar(mods, label)

    # 杀戮之都 douluo_teleport：tick 修复 + setup
    shalu_targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "world" / "datapacks" / "douluo_teleport"),
        ("gen6_world", ROOT / "work_gen6" / "world" / "datapacks" / "douluo_teleport"),
    ]
    for label, base in shalu_targets:
        sync_file(SHALU_TICK_SRC, base / "data" / "douluo" / "functions" / "shalu" / "tick.mcfunction", label)
        sync_file(SHALU_SETUP_SRC, base / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction", label)

    # 任务书同步（沿用 v35 源）
    src_snbt = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"
    for label, p in [
        ("profile_save", PROFILE / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"),
        ("dist_save", DIST / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"),
    ]:
        sync_file(src_snbt, p, label)

    print("done")


if __name__ == "__main__":
    main()