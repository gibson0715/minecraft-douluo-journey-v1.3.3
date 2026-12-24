# -*- coding: utf-8 -*-
"""V1.2.8 / v37 同步：数据包（含任务书进度）+ mod 1.14.0 + FTB 任务书三章到正式实例/DIST/server_test。"""
import shutil
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
DP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
JAR_SRC = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.14.0.jar"
QUEST_SRC = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters"

TS = time.strftime("%Y%m%d_%H%M%S")
BAK = ROOT / "work_gameplay" / "backup" / f"pre_v128_sync_{TS}"
BAK.mkdir(parents=True, exist_ok=True)


def sync_dp(target: Path, label: str):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.copytree(target, BAK / label / "douluo_gameplay", dirs_exist_ok=True)
        shutil.rmtree(target)
    shutil.copytree(DP_SRC, target)
    print("DP ->", label, target)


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
    print("BACKUP:", BAK)
    targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "world" / "datapacks" / "douluo_gameplay"),
        ("gen6_world", ROOT / "work_gen6" / "world" / "datapacks" / "douluo_gameplay"),
    ]
    for label, dp_target in targets:
        sync_dp(dp_target, label)

    for label, mods in [
        ("profile_save", PROFILE / "mods"),
        ("dist_save", DIST / "mods"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "mods"),
    ]:
        sync_jar(mods, label)

    chapters = ["douluo_seagod.snbt", "douluo_shalu.snbt", "douluo_beast_codex.snbt"]
    for label, base in [
        ("profile_save", PROFILE / "config" / "ftbquests" / "quests" / "chapters"),
        ("dist_save", DIST / "config" / "ftbquests" / "quests" / "chapters"),
        ("server_test", ROOT / "work_gameplay" / "server_test" / "config" / "ftbquests" / "quests" / "chapters"),
    ]:
        for name in chapters:
            sync_file(QUEST_SRC / name, base / name, label)

    print("done")


if __name__ == "__main__":
    main()