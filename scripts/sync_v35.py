# -*- coding: utf-8 -*-
"""V1.2.6 / v35 同步：把增量数据包与重建后的资源包同步到所有活跃位置，并做变更前备份。"""
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
DP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
RP_SRC = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"

TS = time.strftime("%Y%m%d_%H%M%S")
BAK = ROOT / "work_gameplay" / "backup" / f"pre_v126_sync_{TS}"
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


def main():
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

    # 额外的资源包 dist 位置
    sync_rp(ROOT / "work_gameplay" / "dist" / "Douluo_Gameplay.zip", "work_dist")

    # 同步任务书章节（源已修改，确保各位置一致）
    src_snbt = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"
    for label, p in [
        ("profile_save", PROFILE / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"),
        ("dist_save", DIST / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt"),
    ]:
        sync_file(src_snbt, p, label)

    # 同步源模板 shalu/setup 到各活跃存档的 douluo_teleport（已 patched，但防止副本不一致）
    src_setup = ROOT / "work_shalu" / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction"
    for label, p in [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "world" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction"),
        ("gen6_world", ROOT / "work_gen6" / "world" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction"),
    ]:
        sync_file(src_setup, p, label)

    print("done")


if __name__ == "__main__":
    main()