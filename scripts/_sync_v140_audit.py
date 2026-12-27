# -*- coding: utf-8 -*-
"""V1.4.0 审计轮：把最新模组 jar 与新数据包同步进 测试服 / 正式实例 两个存档。"""
import shutil
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
REPO = ROOT / "work_gameplay/git_repo_v133"
JAR = REPO / "mod/build/libs/douluo-ui-1.18.0-motion.140.jar"
DP = REPO / "datapack/douluo_gameplay"
TP = REPO / "datapack/douluo_teleport"
ST = ROOT / "work_gameplay/server_test"
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles/斗罗大陆")


def sync_dp(dst_root: Path):
    for name, src in (("douluo_gameplay", DP), ("douluo_teleport", TP)):
        dst = dst_root / name
        if not dst.exists() and name == "douluo_teleport":
            continue
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    return dst_root / "douluo_gameplay"


def sync_jar(mods: Path):
    mods.mkdir(parents=True, exist_ok=True)
    for old in mods.glob("douluo-ui-*.jar"):
        old.unlink()
    shutil.copy2(JAR, mods / JAR.name)


sync_jar(ST / "mods")
sync_dp(ST / "world/datapacks")

sync_jar(PROFILE / "mods")
for save in ("斗罗大陆", "斗罗大陆_新档"):
    p = PROFILE / "saves" / save / "datapacks"
    if p.exists():
        sync_dp(p)
        print("synced save", save)

print("jar", JAR.stat().st_size)