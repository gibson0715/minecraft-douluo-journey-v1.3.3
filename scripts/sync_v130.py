# -*- coding: utf-8 -*-
"""V1.3.0 / v39 同步：数据包 v39 + 资源包 V1.3.0 zip + mod 1.17.0 + 12 章 FTB + V1.3.0 文档
到 正式实例 / DIST / server_test / work_gen6，全部先备份到 backup\\pre_v130_sync_<TS>，最后做哈希比对。"""
import hashlib
import shutil
import time
import zipfile
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
ST = ROOT / "work_gameplay" / "server_test"
DP_SRC = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
RP_SRC = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"
JAR_SRC = ROOT / "work_uimod" / "build" / "libs" / "douluo-ui-1.17.0.jar"
QUEST_SRC = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters"
DOC_ROOT = ROOT / "斗罗大陆_V1.3.0完整说明文档.md"
WORK_DIST_ZIP = ROOT / "work_gameplay" / "dist" / "Douluo_Gameplay.zip"

TS = time.strftime("%Y%m%d_%H%M%S")
BAK = ROOT / "work_gameplay" / "backup" / f"pre_v130_sync_{TS}"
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


def sync_dp(target: Path, label: str):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        shutil.copytree(target, BAK / label / "douluo_gameplay", dirs_exist_ok=True)
        shutil.rmtree(target)
    shutil.copytree(DP_SRC, target)
    print("DP ->", label, target)


def sync_copy(src: Path, target: Path, label: str, backup: bool = True):
    if target.exists() and backup:
        (BAK / label).mkdir(parents=True, exist_ok=True)
        try:
            shutil.copy2(target, BAK / label / (target.name if target != DIST / "Douluo_Gameplay.zip" else "Douluo_Gameplay.zip"))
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
    assert (DIST / "斗罗大陆_V1.3.0完整说明文档.md").exists(), "dist doc missing"
    print("BACKUP:", BAK)

    # 1) 数据包 x4
    dp_targets = [
        ("profile_save", PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("dist_save", DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_gameplay"),
        ("server_test", ST / "world" / "datapacks" / "douluo_gameplay"),
        ("gen6_world", ROOT / "work_gen6" / "world" / "datapacks" / "douluo_gameplay"),
    ]
    for label, t in dp_targets:
        sync_dp(t, label)

    # 2) 资源包：重建一次 zip（work_gameplay\dist），再复制到其余 4 处
    if WORK_DIST_ZIP.exists():
        (BAK / "work_dist").mkdir(parents=True, exist_ok=True)
        shutil.copy2(WORK_DIST_ZIP, BAK / "work_dist" / WORK_DIST_ZIP.name)
    build_zip(RP_SRC, WORK_DIST_ZIP)
    rp_targets = [
        ("profile_save", PROFILE / "resourcepacks" / "Douluo_Gameplay.zip"),
        ("dist_save", DIST / "resourcepacks" / "Douluo_Gameplay.zip"),
        ("server_test", ST / "Douluo_Gameplay.zip"),
        ("gen6_world", ROOT / "work_gen6" / "world" / "resourcepacks" / "Douluo_Gameplay.zip"),
    ]
    for label, t in rp_targets:
        sync_copy(WORK_DIST_ZIP, t, label)

    # 3) 模组 1.17.0 x3（移除旧 1.15.0）
    for label, mods in [
        ("profile_save", PROFILE / "mods"),
        ("dist_save", DIST / "mods"),
        ("server_test", ST / "mods"),
    ]:
        sync_jar(mods, label)

    # 4) FTB 任务书 12 章全量 x3
    qnames = sorted(p.name for p in QUEST_SRC.glob("*.snbt"))
    assert len(qnames) == 12, qnames
    for label, base in [
        ("profile_save", PROFILE / "config" / "ftbquests" / "quests" / "chapters"),
        ("dist_save", DIST / "config" / "ftbquests" / "quests" / "chapters"),
        ("server_test", ST / "config" / "ftbquests" / "quests" / "chapters"),
    ]:
        for name in qnames:
            sync_copy(QUEST_SRC / name, base / name, label, backup=False)
        print("FTB chapters ->", label, len(qnames))

    # 5) V1.3.0 文档 -> DIST（root 已在生成时写好）
    sync_copy(DOC_ROOT, DIST / DOC_ROOT.name, "dist_save")

    # 6) 校验
    print("\n=== VERIFY ===")
    dp_h = tree_hash(DP_SRC)
    print("DP src hash:", dp_h[:16], "files:", sum(1 for p in DP_SRC.rglob("*") if p.is_file()))
    for label, t in dp_targets:
        th = tree_hash(t)
        print("  DP", label, th[:16], "MATCH" if th == dp_h else "MISMATCH!!!")
        assert th == dp_h, label

    z_h = sha256(WORK_DIST_ZIP)
    with zipfile.ZipFile(WORK_DIST_ZIP) as z:
        zn = z.namelist()
        print("RP zip:", len(zn), "entries,", WORK_DIST_ZIP.stat().st_size, "bytes, sha", z_h[:16])
        need = ["assets/douluo/models/item/boss_tangmen_puppet.json",
                "assets/douluo/models/item/sb_xuanbing_snake_emperor.json",
                "assets/douluo/models/item/soulbone_5_4.json",
                "assets/douluo/models/item/npc_story_lou_gao.json",
                "assets/douluo/models/item/npc_story_tangmen_keeper.json",
                "assets/douluo/models/item/npc_story_dugu_garden.json",
                "assets/douluo/models/item/tangmen_bolt.json",
                "assets/douluo/models/item/npc_story_mat_merchant.json",
                "assets/douluo/models/item/npc_story_tool_merchant.json",
                "assets/douluo/models/item/soultool_1.json",
                "assets/douluo/models/item/soultool_2.json",
                "assets/douluo/models/item/soultool_3.json",
                "assets/douluo/models/item/soultool_4.json",
                "assets/douluo/models/item/soultool_5.json",
                "assets/douluo/textures/item/soultool_1.png",
                "assets/douluo/textures/item/soultool_2.png",
                "assets/douluo/textures/item/soultool_3.png",
                "assets/douluo/textures/item/soultool_4.png",
                "assets/douluo/textures/item/soultool_5.png"]
        miss = [n for n in need if n not in zn]
        rpmeta = z.read("pack.mcmeta").decode("utf-8") if "pack.mcmeta" in zn else ""
        print("  RP missing new entries:", miss, "| pack.mcmeta has V1.3.0:", "V1.3.0" in rpmeta)
        assert not miss and "V1.3.0" in rpmeta
        am = z.read("assets/minecraft/models/item/amethyst_shard.json").decode("utf-8")
        assert '"custom_model_data":7050' in am and '"custom_model_data":7051' in am
        assert '"custom_model_data":7046' in am and '"custom_model_data":7047' in am
        sb = z.read("assets/minecraft/models/item/snowball.json").decode("utf-8")
        for c in range(2450, 2455):
            assert ('"custom_model_data":%d' % c) in sb, c
    for label, t in rp_targets:
        ok = t.exists() and sha256(t) == z_h
        print("  RP", label, ok)
        assert ok, label

    j_h = sha256(JAR_SRC)
    print("JAR src:", JAR_SRC.name, JAR_SRC.stat().st_size, j_h[:16])
    for label, mods in [("profile_save", PROFILE / "mods"), ("dist_save", DIST / "mods"), ("server_test", ST / "mods")]:
        jars = sorted(p.name for p in mods.glob("douluo-ui-*.jar"))
        ok = jars == ["douluo-ui-1.17.0.jar"] and sha256(mods / "douluo-ui-1.17.0.jar") == j_h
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
        print("  pack.mcmeta", p.parts[-6], "v39" in txt and "V1.3.0" in txt)
        assert "v39" in txt and "V1.3.0" in txt
    print("done")


if __name__ == "__main__":
    main()