# -*- coding: utf-8 -*-
"""v13 安装：数据包 / 传送包 / FTB 任务书 / 资源包 zip / 客户端模组 / level.dat / options 同步。
同步目标：
  1. 正式实例存档（仅 datapacks 与 level.dat 的数据包开关，不触碰 region/playerdata 等存档内容）
  2. 导出目录里的干净新存档
  3. work_gen6 干净世界源
同步前自动备份 level.dat、options.txt 与 FTB 任务书（保存在 work_gameplay/backup）。
"""
import json
import shutil
import zipfile
from pathlib import Path
import nbtlib

MC = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
PROFILE_SAVE = PROFILE / "saves" / "斗罗大陆"
DIST = MC / "渐渐的斗罗之旅1.10测试版"
DIST_SAVE = DIST / "saves" / "斗罗大陆"
GEN6 = MC / "work_gen6" / "world"
BACKUP = MC / "work_gameplay" / "backup"
BACKUP.mkdir(parents=True, exist_ok=True)

DP_SRC = MC / "work_gameplay" / "datapack" / "douluo_gameplay"
TP_SRC = MC / "work_shalu" / "datapack" / "douluo_teleport"
QUEST_SRC = MC / "work_gameplay" / "ftbquests" / "quests"
RP_DIR = MC / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
MOD_SRC = MC / "work_uimod" / "build" / "libs" / "douluo-ui-1.3.0.jar"
DIST_WORK = MC / "work_gameplay" / "dist"
DIST_WORK.mkdir(parents=True, exist_ok=True)

assert DP_SRC.exists() and TP_SRC.exists() and QUEST_SRC.exists() and RP_DIR.exists() and MOD_SRC.exists()

print("== installing v13 ==")

# 1. 数据包与传送包
for dst_root in (PROFILE_SAVE, DIST_SAVE, GEN6):
    for src, name in ((DP_SRC, "douluo_gameplay"), (TP_SRC, "douluo_teleport")):
        dst = dst_root / "datapacks" / name
        if dst.exists():
            shutil.rmtree(dst)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dst)
        print("datapack ->", dst, sum(1 for _ in dst.rglob("*.mcfunction")), "functions")

# 2. level.dat 启用数据包
for label, lp in (("save", PROFILE_SAVE / "level.dat"), ("dist", DIST_SAVE / "level.dat"), ("gen6", GEN6 / "level.dat")):
    bak = BACKUP / f"{label}_level_v13_pre.dat"
    if not bak.exists():
        shutil.copy2(lp, bak)
    nf = nbtlib.load(lp)
    packs = nf["Data"]["DataPacks"]
    enabled = [str(x) for x in packs["Enabled"]]
    for p in ("file/douluo_gameplay", "file/douluo_teleport"):
        if p not in enabled:
            enabled.append(p)
    packs["Enabled"] = nbtlib.List[nbtlib.String]([nbtlib.String(x) for x in enabled])
    if "Disabled" in packs:
        disabled = [str(x) for x in packs["Disabled"] if str(x) not in ("file/douluo_gameplay", "file/douluo_teleport")]
        packs["Disabled"] = nbtlib.List[nbtlib.String]([nbtlib.String(x) for x in disabled])
    nf.save(lp)
    chk = nbtlib.load(lp)
    en = [str(x) for x in chk["Data"]["DataPacks"]["Enabled"]]
    print("level.dat", label, "enabled:", [x for x in en if "douluo" in x])

# 3. FTB 任务书
for label, cfg in (("profile", PROFILE / "config" / "ftbquests" / "quests"), ("dist", DIST / "config" / "ftbquests" / "quests")):
    if cfg.exists():
        bak = BACKUP / f"ftbquests_quests_{label}_pre_v13"
        if bak.exists():
            shutil.rmtree(bak)
        shutil.copytree(cfg, bak)
        shutil.rmtree(cfg)
    cfg.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(QUEST_SRC, cfg)
    print("ftb quests", label, "->", sum(1 for _ in cfg.rglob("*.snbt")), "snbt files")

# 4. 资源包 zip（校验全部 JSON 后打包）
for p in RP_DIR.rglob("*.json"):
    json.loads(p.read_text(encoding="utf-8"))
tmp_zip = DIST_WORK / "Douluo_Gameplay.zip"
with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(RP_DIR.rglob("*")):
        if p.is_file():
            zf.write(p, p.relative_to(RP_DIR).as_posix())
for dst in (PROFILE / "resourcepacks" / "Douluo_Gameplay.zip", DIST / "resourcepacks" / "Douluo_Gameplay.zip", DIST_WORK / "Douluo_Gameplay.zip"):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.resolve() != tmp_zip.resolve():
        shutil.copy2(tmp_zip, dst)
    print("resourcepack ->", dst, dst.stat().st_size, "bytes")
print("zip entries:", len(zipfile.ZipFile(tmp_zip).namelist()))

# 5. options.txt 资源包启用项
for label, opt in (("profile", PROFILE / "options.txt"), ("dist", DIST / "options.txt")):
    raw = opt.read_text(encoding="utf-8")
    bak = BACKUP / f"options_{label}_pre_v13.txt"
    if not bak.exists():
        shutil.copy2(opt, bak)
    lines = raw.splitlines()
    found = False
    for i, ln in enumerate(lines):
        if ln.startswith("resourcePacks:"):
            arr = json.loads(ln.split(":", 1)[1])
            if "file/Douluo_Gameplay.zip" not in arr:
                arr.append("file/Douluo_Gameplay.zip")
            lines[i] = "resourcePacks:" + json.dumps(arr, ensure_ascii=False, separators=(",", ":"))
            found = True
            print("options", label, "resourcePacks:", arr)
            break
    assert found, f"resourcePacks line not found in {opt}"
    opt.write_text("\n".join(lines) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")

# 6. 客户端模组：替换旧 1.2.0
for mods_dir in (PROFILE / "mods", DIST / "mods"):
    old = mods_dir / "douluo-ui-1.2.0.jar"
    if old.exists():
        old.unlink()
        print("removed old ->", old)
    dst = mods_dir / "douluo-ui-1.3.0.jar"
    shutil.copy2(MOD_SRC, dst)
    print("mod ->", dst, dst.stat().st_size, "bytes")
    leftover = [p.name for p in mods_dir.glob("douluo-ui-*.jar") if p.name != "douluo-ui-1.3.0.jar"]
    assert not leftover, f"leftover old mod jars in {mods_dir}: {leftover}"

print("== v13 install done ==")