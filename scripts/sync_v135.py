# -*- coding: utf-8 -*-
"""V1.3.5 同步：模组 1.18.0 + 数据包 v135 + 资源包 + FTB 13 章 + 拆分后的 `说明文档/`
到 正式实例 / DIST / server_test，并镜像源码/文档/脚本/jar 到 Git 仓库。
同时把旧单文件说明文档移入本次备份并移出根目录与 DIST；backup 只保留最新 1 份。"""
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
REPO = ROOT / "work_gameplay" / "git_repo_v133"
DP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
TP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_teleport"
RP_SRC = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
JAR_SRC = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.18.0.jar"
QUEST_SRC = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters"
DOC_DIR = ROOT / "说明文档"
OLD_DOC = ROOT / "斗罗大陆_V1.3.4完整说明文档.md"
MAINT = ROOT / "项目清理与维护文档.md"
WORK_DIST_ZIP = ROOT / "work_gameplay" / "dist" / "Douluo_Gameplay.zip"
SCRIPTS = ROOT / "work_gameplay" / "scripts"
JAR_NAME = JAR_SRC.name

TS = time.strftime("%Y%m%d_%H%M%S")
BAK = ROOT / "work_gameplay" / "backup" / f"pre_v135_sync_{TS}"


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


def backup_path(target: Path, label: str):
    if target.exists():
        (BAK / label).mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(target, BAK / label / target.name)
        except Exception as e:
            print("  backup warn:", e)


def sync_dp(target: Path, label: str, src: Path = DP_SRC):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.copytree(target, BAK / label / target.name, dirs_exist_ok=True)
        shutil.rmtree(target)
    shutil.copytree(src, target)
    print("DP ->", label, target)


def sync_copy(src: Path, target: Path, label: str):
    backup_path(target, label)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)
    print("FILE ->", target.name, "in", label)


def sync_jar(mods_dir: Path, label: str):
    if not mods_dir.exists():
        print("SKIP no mods dir:", mods_dir)
        return
    for old in mods_dir.glob("douluo-ui-*.jar"):
        if old.name != JAR_NAME:
            (BAK / label / "mods").mkdir(parents=True, exist_ok=True)
            shutil.copy2(old, BAK / label / "mods" / old.name)
            old.unlink()
            print("REMOVED old jar:", old.name)
    dst = mods_dir / JAR_NAME
    if dst.exists():
        (BAK / label / "mods").mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, BAK / label / "mods" / (dst.name + ".prev"))
    shutil.copy2(JAR_SRC, dst)
    print("JAR ->", dst, dst.stat().st_size)


def mirror_docs(src: Path, target: Path, label: str):
    if target.exists():
        shutil.copytree(target, BAK / label / target.name, dirs_exist_ok=True)
        shutil.rmtree(target)
    shutil.copytree(src, target)
    print("DOCS ->", label, target)


def main():
    for p in [JAR_SRC, DOC_DIR, TP_SRC, MAINT]:
        assert p.exists(), p
    assert (DOC_DIR / "README.md").exists()
    assert (DOC_DIR / "01_玩家手册_V1.3.5.md").exists()
    assert (DOC_DIR / "版本记录" / "V1.3.5.md").exists()
    BAK.mkdir(parents=True, exist_ok=True)
    print("BACKUP:", BAK)

    # 1) 数据包 x3
    dp_targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("server_test", ST / "world" / "datapacks" / "douluo_gameplay"),
    ]
    for label, t in dp_targets:
        sync_dp(t, label)

    # 1b) 世界数据包 douluo_teleport x3
    tp_targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport"),
        ("server_test", ST / "world" / "datapacks" / "douluo_teleport"),
    ]
    for label, t in tp_targets:
        sync_dp(t, label, TP_SRC)

    # 2) 资源包 zip 重建并同步三处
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

    # 3) 模组 1.18.0 x3（移除旧 1.17.2）
    for label, mods in [
        ("profile_save", PROFILE / "mods"),
        ("dist_save", DIST / "mods"),
        ("server_test", ST / "mods"),
    ]:
        sync_jar(mods, label)

    # 4) FTB 13 章 x3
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

    # 5) 文档：新 `说明文档/` 进 DIST 与仓库 docs；旧单文件移入备份并移出根目录/DIST
    old_docs = []
    for p in sorted(list(DIST.glob("斗罗大陆_*说明*.md")) + list(DIST.glob("说明文档"))):
        old_docs.append(p.name)
        (BAK / "dist_old_docs").mkdir(parents=True, exist_ok=True)
        if p.is_dir():
            shutil.copytree(p, BAK / "dist_old_docs" / p.name, dirs_exist_ok=True)
            shutil.rmtree(p)
        else:
            shutil.move(str(p), str(BAK / "dist_old_docs" / p.name))
    if old_docs:
        print("MOVED old docs out of DIST:", old_docs)
    mirror_docs(DOC_DIR, DIST / "说明文档", "dist_docs")
    if OLD_DOC.exists():
        (BAK / "root_old_doc").mkdir(parents=True, exist_ok=True)
        shutil.move(str(OLD_DOC), str(BAK / "root_old_doc" / OLD_DOC.name))
        print("MOVED old root doc into backup:", OLD_DOC.name)
    # 仓库 docs
    repo_docs = REPO / "docs"
    mirror_docs(DOC_DIR, repo_docs / "说明文档", "repo_docs")
    old_repo_doc = repo_docs / "斗罗大陆_V1.3.4完整说明文档.md"
    if old_repo_doc.exists():
        old_repo_doc.unlink()
        print("REMOVED old repo doc:", old_repo_doc.name)
    backup_path(repo_docs / "项目清理与维护文档.md", "repo_docs")
    shutil.copy2(MAINT, repo_docs / "项目清理与维护文档.md")
    print("MAINT -> repo docs")

    # 6) 镜像模组源码/构建配置/jar/脚本到仓库
    src_dir = ROOT / "work_uimod" / "src"
    if (REPO / "mod" / "src").exists():
        shutil.copytree(REPO / "mod" / "src", BAK / "repo_mod_src_prev", dirs_exist_ok=True)
    shutil.copytree(src_dir, REPO / "mod" / "src", dirs_exist_ok=True)
    shutil.copy2(ROOT / "work_uimod" / "gradle.properties", REPO / "mod" / "gradle.properties")
    rbuild = REPO / "mod" / "build"
    rbuild.mkdir(parents=True, exist_ok=True)
    for old in rbuild.glob("douluo-ui-*.jar"):
        (BAK / "repo_mod_build").mkdir(parents=True, exist_ok=True)
        shutil.copy2(old, BAK / "repo_mod_build" / old.name)
        old.unlink()
        print("REMOVED repo old jar:", old.name)
    shutil.copy2(JAR_SRC, rbuild / JAR_NAME)
    print("MIRROR repo mod src + jar:", JAR_NAME)

    for name in ["build_docs_v135.py", "sync_v135.py", "build_mrpack_v135.py", "build_pcl_v135.py", "_probe_v135.py"]:
        src = SCRIPTS / name
        if src.exists():
            target = REPO / "scripts" / name
            backup_path(target, "repo_scripts")
            shutil.copy2(src, target)
            print("SCRIPT -> repo", name)

    # 7) 校验
    print("\n=== VERIFY ===")
    dp_h = tree_hash(DP_SRC)
    print("DP src hash:", dp_h[:16], "files:", sum(1 for p in DP_SRC.rglob("*") if p.is_file()))
    assert (DP_SRC / "pack.mcmeta").read_text(encoding="utf-8").find("v135") >= 0
    for label, t in dp_targets:
        th = tree_hash(t)
        print("  DP", label, th[:16], "MATCH" if th == dp_h else "MISMATCH!!!")
        assert th == dp_h, label
    # 仓库数据包应与 canonical 一致
    repo_dp = REPO / "datapack" / "douluo_gameplay"
    if repo_dp.exists():
        shutil.rmtree(repo_dp)
    shutil.copytree(DP_SRC, repo_dp)
    print("  DP repo MATCH (synced)", tree_hash(repo_dp)[:16])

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
                assert part["probability"] == 0.002, (label, bp.name, part["probability"])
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
        ok = jars == [JAR_NAME] and sha256(mods / JAR_NAME) == j_h
        print("  JAR", label, jars, "MATCH" if ok else "MISMATCH!!!")
        assert ok, label
    assert sha256(rbuild / JAR_NAME) == j_h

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
        ok = "v135" in txt and "V1.3.5" in txt
        print("  pack.mcmeta", p.parts[-6], ok)
        assert ok

    for g in ["asura", "angel", "rakshasa", "food", "jiucai"]:
        for label, t in dp_targets[:3]:
            assert (t / "data" / "douluo" / "advancements" / "gameplay" / "god" / (g + ".json")).exists(), (label, g)
    print("  god advancements present x5 x3")

    # 文档校验：根 / DIST / 仓库完全一致，旧单文件不存在
    doc_h = tree_hash(DOC_DIR)
    doc_count = sum(1 for p in DOC_DIR.rglob("*") if p.is_file())
    print("DOC src:", doc_h[:16], "files:", doc_count)
    assert doc_count == 14, doc_count
    for label, t in [("dist_docs", DIST / "说明文档"), ("repo_docs", repo_docs / "说明文档")]:
        th = tree_hash(t)
        print("  DOCS", label, th[:16], "MATCH" if th == doc_h else "MISMATCH!!!")
        assert th == doc_h, label
    assert not OLD_DOC.exists()
    assert not list(DIST.glob("斗罗大陆_*说明*.md")), list(DIST.glob("斗罗大陆_*说明*.md"))
    assert not old_repo_doc.exists()
    assert sha256(MAINT) == sha256(repo_docs / "项目清理与维护文档.md")
    print("  OLD single doc removed from root/DIST/repo; maintenance doc sync MATCH")

    # 8) backup 只保留本次（最新）1 份
    bak_root = ROOT / "work_gameplay" / "backup"
    bak_root.mkdir(parents=True, exist_ok=True)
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