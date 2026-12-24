# -*- coding: utf-8 -*-
"""安装 v9 玩法资源：数据包、FTB 任务书、资源包、level.dat 数据包启用项与 options 资源包列表。"""
import json
import shutil
import sys
import zipfile
from pathlib import Path

import nbtlib

MC = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
SAVE = PROFILE / "saves" / "斗罗大陆"
GEN6 = MC / "work_gen6" / "world"
BACKUP = MC / "work_gameplay" / "backup"
BACKUP.mkdir(parents=True, exist_ok=True)

DP_SRC = MC / "work_gameplay" / "datapack" / "douluo_gameplay"
TP_SRC = MC / "work_shalu" / "datapack" / "douluo_teleport"
QUEST_SRC = MC / "work_gameplay" / "ftbquests" / "quests"
RP_DIR = MC / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
DIST = MC / "work_gameplay" / "dist"
DIST.mkdir(parents=True, exist_ok=True)

# 0. 确认游戏未运行（java 进程仅允许没有，或非 profile 的残留）
# 仅打印提示，不主动杀进程
print("== installing v9 gameplay ==")

# 1. 数据包：正式存档 + work_gen6
for dst in (SAVE / "datapacks" / "douluo_gameplay", GEN6 / "datapacks" / "douluo_gameplay"):
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(DP_SRC, dst)
    print("datapack ->", dst)

# 2. douluo_teleport 同步（含 shalu/setup 命令方块修复与 spawn 出生点更新）
for dst in (SAVE / "datapacks" / "douluo_teleport", GEN6 / "datapacks" / "douluo_teleport"):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(TP_SRC, dst)
    print("teleport pack ->", dst)

# 3. level.dat：启用 file/douluo_gameplay
for lp in (SAVE / "level.dat", GEN6 / "level.dat"):
    bak = BACKUP / (("save" if lp.parent == SAVE else "gen6") + "_level_v9_pre.dat")
    if not bak.exists():
        shutil.copy2(lp, bak)
    nf = nbtlib.load(lp)
    enabled = [str(x) for x in nf["Data"]["DataPacks"]["Enabled"]]
    if "file/douluo_gameplay" not in enabled:
        enabled.append("file/douluo_gameplay")
    if "file/douluo_teleport" not in enabled:
        enabled.append("file/douluo_teleport")
    nf["Data"]["DataPacks"]["Enabled"] = nbtlib.List[nbtlib.String]([nbtlib.String(x) for x in enabled])
    nf.save(lp)
    chk = nbtlib.load(lp)
    print("level.dat", lp, "enabled=", [str(x) for x in chk["Data"]["DataPacks"]["Enabled"]],
          "spawn=", int(chk["Data"]["SpawnX"]), int(chk["Data"]["SpawnY"]), int(chk["Data"]["SpawnZ"]))

# 4. FTB Quests
cfg = PROFILE / "config" / "ftbquests" / "quests"
if cfg.exists():
    bak = BACKUP / "ftbquests_quests_pre_v9"
    if bak.exists():
        shutil.rmtree(bak)
    shutil.copytree(cfg, bak)
    shutil.rmtree(cfg)
cfg.parent.mkdir(parents=True, exist_ok=True)
shutil.copytree(QUEST_SRC, cfg)
print("ftb quests ->", cfg, "files:", sum(1 for _ in cfg.rglob("*") if _.is_file()))

# 5. 资源包 zip
zip_path = PROFILE / "resourcepacks" / "Douluo_Gameplay.zip"
if zip_path.exists():
    shutil.copy2(zip_path, BACKUP / "Douluo_Gameplay_prev.zip")
# 校验 JSON
for p in RP_DIR.rglob("*.json"):
    json.loads(p.read_text(encoding="utf-8"))
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(RP_DIR.rglob("*")):
        if p.is_file():
            zf.write(p, p.relative_to(RP_DIR).as_posix())
shutil.copy2(zip_path, DIST / "Douluo_Gameplay.zip")
print("resourcepack ->", zip_path, zip_path.stat().st_size, "bytes; entries", len(zipfile.ZipFile(zip_path).namelist()))

# 6. options.txt 资源包列表
opt = PROFILE / "options.txt"
raw = opt.read_text(encoding="utf-8")
if not (BACKUP / "options_pre_v9.txt").exists():
    shutil.copy2(opt, BACKUP / "options_pre_v9.txt")
lines = raw.splitlines()
found = False
for i, ln in enumerate(lines):
    if ln.startswith("resourcePacks:"):
        arr = json.loads(ln.split(":", 1)[1])
        if "file/Douluo_Gameplay.zip" not in arr:
            arr.append("file/Douluo_Gameplay.zip")
        lines[i] = "resourcePacks:" + json.dumps(arr, ensure_ascii=False, separators=(",", ":"))
        found = True
        print("options resourcePacks=", lines[i])
        break
if not found:
    print("WARN resourcePacks line not found in options.txt")
opt.write_text("\n".join(lines) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")

# 7. 同步小份资料：复制 zip 到项目 dist
print("== done ==")