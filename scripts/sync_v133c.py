# -*- coding: utf-8 -*-
"""V1.3.3 第三批同步：数据包 + 资源包 V1.3.3 zip + mod 1.17.2 + 13 章 FTB + 重排后的 V1.3.3 文档
到 正式实例 / DIST / server_test；旧版本说明文档移入备份，避免打包混入。
维护规则（2026-12-24 起）：work_gen6 等旧地图工作目录已清理，不再同步；备份目录只保留最新 1 份。"""
import hashlib
import json
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
ST = ROOT / "work_gameplay" / "server_test"
DP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
TP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_teleport"
RP_SRC = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
JAR_SRC = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.2.jar"
QUEST_SRC = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters"
DOC_ROOT = ROOT / "斗罗大陆_V1.3.3完整说明文档.md"
WORK_DIST_ZIP = ROOT / "work_gameplay" / "dist" / "Douluo_Gameplay.zip"

TS = time.strftime("%Y%m%d_%H%M%S")
BAK = ROOT / "work_gameplay" / "backup" / f"pre_v133c_sync_{TS}"
BAK.mkdir(parents=True, exist_ok=True)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_hash(d: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(d.rglob("*")):
        if p.is_file():
            h.update(p.relative_to(d).as_posix().encode("utf-8"))
            h.update(sha256(p).encode("ascii"))
    return h.hexdigest()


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
    print("ZIP built:", out_zip.name, out_zip.stat().st_size)


def sync_dp(target: Path, label: str, src: Path = DP_SRC):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.copytree(target, BAK / label / target.name, dirs_exist_ok=True)
        shutil.rmtree(target)
    shutil.copytree(src, target)
    print("DP ->", label, target)


def sync_copy(src: Path, target: Path, label: str):
    if target.exists():
        (BAK / label).mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(target, BAK / label / target.name)
        except Exception as e:
            print("  backup warn:", e)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
    print("FILE ->", target.name, "in", label)


def sync_jar(mods_dir: Path, label: str):
    if not mods_dir.exists():
        print("SKIP no mods dir:", mods_dir)
        return
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name != JAR_SRC.name:
            (BAK / label / "mods").mkdir(parents=True, exist_ok=True)
            shutil.copy2(old, BAK / label / "mods" / old.name)
            old.unlink()
            print("REMOVED old jar:", old.name)
    dst = mods_dir / JAR_SRC.name
    if dst.exists():
        (BAK / label / "mods").mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, BAK / label / "mods" / (dst.name + ".prev"))
    shutil.copy2(JAR_SRC, dst)
    print("JAR ->", dst, dst.stat().st_size)


def main():
    assert JAR_SRC.exists(), JAR_SRC
    assert DOC_ROOT.exists(), DOC_ROOT
    assert TP_SRC.exists(), TP_SRC
    print("BACKUP:", BAK)

    # 1) 数据包 x3（work_gen6 等旧地图工作目录已清理，不再作为同步目标）
    dp_targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("server_test", ST / "world" / "datapacks" / "douluo_gameplay"),
    ]
    for label, t in dp_targets:
        sync_dp(t, label)

    # 1b) 世界自带数据包 douluo_teleport（维度 / 群系 / 传送）：纳入版本管理并三处同步
    tp_targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport"),
        ("server_test", ST / "world" / "datapacks" / "douluo_teleport"),
    ]
    for label, t in tp_targets:
        sync_dp(t, label, TP_SRC)

    # 2) 资源包：重建 zip，再复制到其余 4 处
    if WORK_DIST_ZIP.exists():
        (BAK / "work_dist").mkdir(parents=True, exist_ok=True)
        shutil.copy2(WORK_DIST_ZIP, BAK / "work_dist" / WORK_DIST_ZIP.name)
    build_zip(RP_SRC, WORK_DIST_ZIP)
    rp_targets = [
        ("profile_save", PROFILE / "resourcepacks" / "Douluo_Gameplay.zip"),
        ("dist_save", DIST / "resourcepacks" / "Douluo_Gameplay.zip"),
        ("server_test", ST / "Douluo_Gameplay.zip"),
    ]
    for label, t in rp_targets:
        sync_copy(WORK_DIST_ZIP, t, label)

    # 3) 模组 1.17.2 x3（移除旧 1.17.1）
    for label, mods in [
        ("profile_save", PROFILE / "mods"),
        ("dist_save", DIST / "mods"),
        ("server_test", ST / "mods"),
    ]:
        sync_jar(mods, label)

    # 4) FTB 任务书 13 章全量 x3
    qnames = sorted(p.name for p in QUEST_SRC.glob("*.snbt"))
    assert len(qnames) == 13, qnames
    for label, base in [
        ("profile_save", PROFILE / "config" / "ftbquests" / "quests" / "chapters"),
        ("dist_save", DIST / "config" / "ftbquests" / "quests" / "chapters"),
        ("server_test", ST / "config" / "ftbquests" / "quests" / "chapters"),
    ]:
        for name in qnames:
            sync_copy(QUEST_SRC / name, base / name, label)
        print("FTB chapters ->", label, len(qnames))

    # 5) 文档：DIST 只保留当前版 V1.3.3 说明文档；所有旧版本文档/玩法说明移入备份
    old_docs = []
    for p in sorted(DIST.glob("斗罗大陆_*说明*.md")):
        if p.name != DOC_ROOT.name:
            old_docs.append(p.name)
            (BAK / "dist_old_docs").mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(BAK / "dist_old_docs" / p.name))
    if old_docs:
        print("MOVED old docs out of DIST:", old_docs)
    sync_copy(DOC_ROOT, DIST / DOC_ROOT.name, "dist_save")

    # 6) 校验
    print("\n=== VERIFY ===")
    dp_h = tree_hash(DP_SRC)
    print("DP src hash:", dp_h[:16], "files:", sum(1 for p in DP_SRC.rglob("*") if p.is_file()))
    for label, t in dp_targets:
        th = tree_hash(t)
        print("  DP", label, th[:16], "MATCH" if th == dp_h else "MISMATCH!!!")
        assert th == dp_h, label

    tp_h = tree_hash(TP_SRC)
    print("TP src hash:", tp_h[:16], "files:", sum(1 for p in TP_SRC.rglob("*") if p.is_file()))
    for label, t in tp_targets:
        th = tree_hash(t)
        print("  TP", label, th[:16], "MATCH" if th == tp_h else "MISMATCH!!!")
        assert th == tp_h, label
        for bp in sorted((t / "data" / "douluo" / "worldgen" / "biome").glob("shalu_*.json")):
            bj = json.loads(bp.read_text(encoding="utf-8"))
            part = (bj.get("effects") or {}).get("particle")
            if part:
                prob = part["probability"]
                assert prob == 0.002, (label, bp.name, prob)
    print("  TP Slaughter City biome particle probabilities all = 0.002")

    z_h = sha256(WORK_DIST_ZIP)
    with zipfile.ZipFile(WORK_DIST_ZIP) as z:
        zn = z.namelist()
        print("RP zip:", len(zn), "entries,", WORK_DIST_ZIP.stat().st_size, "bytes, sha", z_h[:16])
        need = [
            "assets/minecraft/textures/models/armor/seagod_layer_1.png",
            "assets/minecraft/textures/models/armor/seagod_layer_2.png",
            "assets/douluo/textures/item/seagod_helmet.png",
            "assets/douluo/textures/item/seagod_chestplate.png",
            "assets/douluo/textures/item/seagod_leggings.png",
            "assets/douluo/textures/item/seagod_boots.png",
            "assets/douluo/models/item/seagod_helmet.json",
            "assets/douluo/models/item/seagod_chestplate.json",
            "assets/douluo/models/item/seagod_leggings.json",
            "assets/douluo/models/item/seagod_boots.json",
            "assets/douluo/models/item/soultool_1.json",
            "assets/douluo/models/item/bonebox_5.json",
        ]
        miss = [n for n in need if n not in zn]
        rpmeta = z.read("pack.mcmeta").decode("utf-8") if "pack.mcmeta" in zn else ""
        print("  RP missing new entries:", miss, "| pack.mcmeta has V1.3.3:", "V1.3.3" in rpmeta)
        assert not miss and "V1.3.3" in rpmeta and "海神神装" in rpmeta
        lang = z.read("assets/douluo/lang/zh_cn.json").decode("utf-8")
        assert "item.douluo.seagod_helmet" in lang and "海神神装·海神战靴" in lang
    for label, t in rp_targets:
        ok = t.exists() and sha256(t) == z_h
        print("  RP", label, ok)
        assert ok, label

    j_h = sha256(JAR_SRC)
    print("JAR src:", JAR_SRC.name, JAR_SRC.stat().st_size, j_h[:16])
    for label, mods in [("profile_save", PROFILE / "mods"), ("dist_save", DIST / "mods"), ("server_test", ST / "mods")]:
        jars = sorted(p.name for p in mods.glob("douluo-ui-*.jar"))
        ok = jars == ["douluo-ui-1.17.2.jar"] and sha256(mods / "douluo-ui-1.17.2.jar") == j_h
        print("  JAR", label, jars, "MATCH" if ok else "MISMATCH!!!")
        assert ok, label

    for label, base in [
        ("profile_save", PROFILE / "config" / "ftbquests" / "quests" / "chapters"),
        ("dist_save", DIST / "config" / "ftbquests" / "quests" / "chapters"),
        ("server_test", ST / "config" / "ftbquests" / "quests" / "chapters"),
    ]:
        names = sorted(p.name for p in base.glob("*.snbt"))
        ok = names == qnames and all(sha256(base / n) == sha256(QUEST_SRC / n) for n in qnames)
        print("  FTB", label, len(names), "MATCH" if ok else "MISMATCH!!!")
        assert ok, label

    for p in [PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay" / "pack.mcmeta",
              DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay" / "pack.mcmeta",
              ST / "world" / "datapacks" / "douluo_gameplay" / "pack.mcmeta"]:
        txt = p.read_text(encoding="utf-8")
        ok = "v44" in txt and "V1.3.4" in txt and "seagod" in txt
        print("  pack.mcmeta", p.parts[-6], ok)
        assert ok

    for g in ["asura", "angel", "rakshasa", "food", "jiucai"]:
        for label, t in dp_targets[:3]:
            assert (t / "data" / "douluo" / "advancements" / "gameplay" / "god" / (g + ".json")).exists(), (label, g)
    print("  god advancements present x5 x3")

    doc_dst = DIST / DOC_ROOT.name
    assert doc_dst.exists() and sha256(doc_dst) == sha256(DOC_ROOT)
    docs_in_dist = sorted(p.name for p in DIST.glob("斗罗大陆_V1.*完整说明文档.md"))
    assert docs_in_dist == [DOC_ROOT.name], docs_in_dist
    print("  DOC dist MATCH & only one version doc:", doc_dst.name, doc_dst.stat().st_size)

    # 7) 维护规则：work_gameplay/backup 只保留本次（最新）1 份快照
    bak_root = ROOT / "work_gameplay" / "backup"
    for old in sorted(bak_root.iterdir()):
        if old.resolve() == BAK.resolve():
            continue
        if old.is_dir():
            shutil.rmtree(old)
        else:
            old.unlink()
        print("  backup pruned:", old.name)
    print("done")


if __name__ == "__main__":
    main()