"""Offline fresh world from the public 1.4.1 release, Python 3.11+."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[2]
VERSION = "1.4.2"
MOD = "1.18.0-motion.141.atelier"
BASE = "7d9a1718f1d33c54a0de04b19fe8170bf9bfbc0ab1018a8f72a7732f24727357"
# Only regions written and verified by world_interior. Never collect saves from a launcher.
REGIONS = "f75c7122a5670112dc60c0d38b7167b73e2c4ec3b41c95c5f3c92587fc2422df"
INDEX = "modrinth.index.json"
OV = "overrides/"
WORLD = OV + "saves/斗罗大陆/"
OPT = OV + "options.txt"
LAYER = "Douluo_Atelier.zip"
KEYS = {"key_iris.keybind.toggleShaders": "left.bracket",
        "key_key.advancements": "period",
        "key_key.ftbquests.quests": "f6"}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def options(data):
    lines = data.decode("utf-8").splitlines()
    found = set()
    for i, line in enumerate(lines):
        key, _, value = line.partition(":")
        if key not in KEYS and key != "resourcePacks":
            continue
        check(key not in found, "duplicate key " + key)
        found.add(key)
        if key == "resourcePacks":
            packs = json.loads(value)
            check(packs[-1] == "file/Douluo_Repair.zip", "unknown pack stack")
            value = json.dumps([*packs, "file/" + LAYER], separators=(",", ":"))
        else:
            value = "key.keyboard." + KEYS[key]
        lines[i] = key + ":" + value
    check(found == set(KEYS) | {"resourcePacks"}, "incomplete option set")
    return ("\n".join(lines) + "\n").encode()


def check_layers(jar, art):
    with zipfile.ZipFile(jar) as mod:
        meta = json.loads(mod.read("fabric.mod.json"))
        check(meta["id"] == "douluoui" and meta["version"] == MOD, meta["version"])
        check(not any(p.startswith("stage/") or "IrisLampMixin" in p for p in mod.namelist()), "QA mixin")
        check(mod.testzip() is None, "mod CRC")
    with zipfile.ZipFile(art) as tex:
        check(tex.testzip() is None, "resources CRC")
        check(not any("shaders/" in p for p in tex.namelist()), "unexpected shader override")
        ids = {s["predicate"].get("custom_model_data") for s in
               json.loads(tex.read("assets/minecraft/models/item/snowball.json"))["overrides"]}
        check(set(range(3001, 3011)) <= ids, "missing skill symbols")


def additions(args, release):
    index = json.loads(release.read(INDEX))
    check(index["versionId"] == "1.4.1" and index["files"] == [], "bad source index")
    index.update(versionId=VERSION, name="渐渐的斗罗之旅 · " + VERSION,
                 summary="渐渐的斗罗之旅。原作 渐渐，特效与审核 Terence。Minecraft 1.20.1 Fabric。"
                         "战斗与场景测试版，含独立初始地图、十六武魂、柔和环境受光及原版 BSL 和 Complementary 光影。")
    items = {INDEX: (json.dumps(index, ensure_ascii=False, indent=2) + "\n").encode(),
             OPT: options(release.read(OPT)),
             OV + "mods/douluo-ui-" + MOD + ".jar": args.jar,
             OV + "resourcepacks/" + LAYER: args.resources}
    if args.gameplay is not None:
        with zipfile.ZipFile(args.gameplay) as gameplay:
            check(gameplay.testzip() is None, "gameplay pack CRC")
            tree = json.loads(gameplay.read("assets/minecraft/models/item/snowball.json"))
            models = {row["predicate"].get("custom_model_data"): row["model"]
                      for row in tree["overrides"]}
            for item_id in range(2340, 2347):
                model = models.get(item_id)
                check(model is not None, f"missing gameplay item {item_id}")
                namespace, path = model.split(":", 1)
                check(f"assets/{namespace}/models/{path}.json" in gameplay.namelist(), model)
        items[OV + "resourcepacks/Douluo_Gameplay.zip"] = args.gameplay.read_bytes()
    report = json.loads(args.report.read_text("utf-8"))
    regions = sorted(x.replace("\\", "/") for x in report["regions"])
    check(len(regions) == len(set(regions)) == 46 and report["blocks"] == 603224, "map report")
    check(len(report["sites"]) == 45 and not any(s.get("unreached") or s.get("unreached_bays")
                                                for s in report["sites"].values()), "unreachable location")
    sha = hashlib.sha256()
    for name in regions:
        check(WORLD + name in release.namelist() and name.endswith(".mca"), name)
        path = args.map / name
        sha.update(f"{digest(path)}  {name}\n".encode())
        items[WORLD + name] = path
    check(sha.hexdigest() == REGIONS, "region digests differ. Check the world build.")
    for pack in ("douluo_gameplay", "douluo_teleport"):
        folder = ROOT / "datapack" / pack
        for src in folder.rglob("*"):
            if not src.is_file():
                continue
            check(src.suffix in {".mcfunction", ".json", ".mcmeta"}, src)
            rel = src.relative_to(folder).as_posix()
            check(not src.is_symlink() and not rel.startswith("."), src)
            data = src.read_bytes().replace(b"\r\n", b"\n")
            if src.suffix != ".mcfunction":
                json.loads(data)
            items[WORLD + "datapacks/" + pack + "/" + rel] = data
    for name, src in [("战斗预览_先读我.txt", "玩家须知.txt"), ("说明文档/战斗与场景更新.md", "更新与验收.md"),
                      ("说明文档/资源来源.md", "资源来源.md")]:
        items[OV + name] = (ROOT / "docs" / "atelier" / src).read_bytes().replace(b"\r\n", b"\n")
    return items


def entry(name):
    info = zipfile.ZipInfo(name, (2026, 12, 27, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.compress_type = zipfile.ZIP_STORED if name.endswith((".zip", ".jar", ".png")) else zipfile.ZIP_DEFLATED
    return info


def materialize(args):
    check(digest(args.source) == BASE, "please supply the original 1.4.1 .mrpack")
    check_layers(args.jar, args.resources)
    with zipfile.ZipFile(args.source) as donor:
        changed = additions(args, donor)
        retained = {k for k in donor.namelist() if k not in changed and
                    not k.startswith((WORLD + "datapacks/", OV + "mods/douluo-ui-"))}
        names = retained | set(changed)
        check(len(names) == len({k.casefold() for k in names}), "duplicate entries")
        for name in names:
            check(name == INDEX or (name.startswith(OV) and "\\" not in name and ".." not in name.split("/")), name)
            if name.startswith(OV + "saves/"):
                check(name.startswith(WORLD) and (name.startswith(WORLD + "datapacks/") or
                      name == WORLD + "level.dat" or name.endswith(".mca")), name)
        check(len([k for k in names if k.startswith(OV + "mods/")]) == 40, "mod count")
        check(len([k for k in names if k.startswith(OV + "shaderpacks/")]) == 2, "shader pack count")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        if not args.verify_only:
            with zipfile.ZipFile(args.output, "x", allowZip64=True) as out:
                for name in [INDEX] + sorted(names - {INDEX}):
                    meta = entry(name)
                    item = changed.get(name)
                    if isinstance(item, bytes):
                        out.writestr(meta, item)
                    else:
                        with (item.open("rb") if item else donor.open(name)) as stream, out.open(meta, "w") as dst:
                            shutil.copyfileobj(stream, dst, 256 * 1024)
        with zipfile.ZipFile(args.output) as result:
            check(len(names) == len(result.namelist()) and set(result.namelist()) == names, "unexpected files")
            for name in retained:
                a, b = result.getinfo(name), donor.getinfo(name)
                check((a.CRC, a.file_size) == (b.CRC, b.file_size), name)
            for name, item in changed.items():
                expected = hashlib.sha256(item).hexdigest() if isinstance(item, bytes) else digest(item)
                with result.open(name) as stream:
                    check(hashlib.file_digest(stream, "sha256").hexdigest() == expected, name)
            for name in retained:
                if name.startswith(OV + "shaderpacks/") or name == OV + "config/iris.properties":
                    check(result.read(name) == donor.read(name), name)
            check(result.testzip() is None, "pack CRC")
        print("PASS", len(names), "files. Fresh public level, 46 patched regions. Both stock shaders intact.")
    print("SHA256", digest(args.output), args.output.name, args.output.stat().st_size)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "jar", "resources", "map", "report", "output"):
        cli.add_argument("--" + arg, required=True, type=Path)
    cli.add_argument("--gameplay", type=Path, help="updated Douluo_Gameplay.zip with V1.4.2 item models")
    cli.add_argument("--verify-only", action="store_true")
    materialize(cli.parse_args())
