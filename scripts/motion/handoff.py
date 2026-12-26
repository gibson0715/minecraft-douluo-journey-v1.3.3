"""Create a portable update for an existing instance. Works from a clean checkout.
Does not read a game directory, user data, account settings or private paths.
"""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from verify import check

REPO = Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path, help="Path for a new zip")
    ap.add_argument("--root", type=Path, default=REPO)
    ap.add_argument("--jar", type=Path, help="Override the preview jar with a matching build")
    ap.add_argument("--repair", type=Path, help="Optional local model overlay from fix_pack.py")
    args = ap.parse_args()
    root = args.root.resolve()
    preview = root / "preview"
    jar = args.jar or next(preview.glob("douluo-ui-*-motion.*.jar"))
    check(root, jar)
    dest = args.output.resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        raise FileExistsError("Select a new archive path. Nothing is overwritten.")
    files = {}
    def add(path, target):
        if path.is_symlink() or not path.is_file() or target in files:
            raise ValueError(path)
        files[target] = path

    add(jar, "实例目录/mods/" + jar.name)
    add(root / "resourcepacks/Douluo_Motion.zip", "实例目录/resourcepacks/Douluo_Motion.zip")
    if args.repair:
        with ZipFile(args.repair) as z:
            if z.testzip() or "pack.mcmeta" not in z.namelist():
                raise ValueError("Invalid repair pack")
            for n in z.namelist():
                if n != "pack.mcmeta" and (not n.startswith("assets/douluo/models/") or ".." in n or not n.endswith(".json")):
                    raise ValueError(n)
                json.loads(z.read(n))
        add(args.repair,"实例目录/resourcepacks/Douluo_Repair.zip")
    for f in sorted((root / "ftbquests/quests").rglob("*.snbt")):
        add(f, "实例目录/config/" + f.relative_to(root).as_posix())
    for pack in ("douluo_gameplay", "douluo_teleport"):
        for f in sorted((root / "datapack" / pack).rglob("*")):
            if f.is_file() and f.suffix in (".mcfunction", ".json", ".mcmeta"):
                add(f, "世界目录/datapacks/" + f.relative_to(root/"datapack").as_posix())
    for name in ("README.md", "测试记录.md"):
        f = preview / name
        if f.exists():
            add(f, "先读我.md" if name == "README.md" else name)
    add(root / "docs/魂环引导与吸收.md","魂环引导与吸收.md")
    add(root / "scripts/motion/README.md", "开发交接.md")
    for f in sorted((preview / "实拍").glob("*.png")):
        add(f, "实拍/" + f.name)
    for f in sorted(preview.glob("Photon_*.zip")):
        add(f, f.name)

    def portable(key, path):
        if key not in ("先读我.md", "开发交接.md"):
            return path.read_bytes()
        doc = path.read_text("utf8")
        if key == "先读我.md":
            doc = (doc.replace("](" + jar.name + ")", "](实例目录/mods/" + jar.name + ")")
                   .replace("](地标增建/", "](可选/地标增建/")
                   .replace("](../scripts/motion/world/", "](可选/地标增建/")
                   .replace("](../scripts/motion/settings/", "](可选/光影预设/")
                   .replace("](../scripts/motion/README.md)", "](开发交接.md)")
                   .replace("](../docs/", "]("))
            doc = doc.replace("将仓库的 `datapack/", "将本包的 `世界目录/datapacks/").replace("`datapack/douluo_teleport","`世界目录/datapacks/douluo_teleport")
            doc = doc.replace("将 `ftbquests`", "将 `实例目录/config/ftbquests`")
        else:
            import re
            doc = (doc.replace("](../../preview/README.md)", "](先读我.md)")
                   .replace("](../../preview/地标增建/", "](可选/地标增建/")
                   .replace("](../../preview/", "]("))
            doc = re.sub(r"\[([^]]+)\]\(\.\./\.\./([^)]+)\)", r"`\2`", doc)
        return doc.encode("utf8")
    for f in sorted((root / "scripts/motion/settings").glob("Solas*.txt")):
        add(f, "可选/光影预设/" + f.name)
    for f in sorted((root / "scripts/motion/world").glob("*.md")):
        add(f, "可选/地标增建/" + f.name)
    for f in sorted((preview / "作者资料").rglob("*")):
        if f.suffix in (".csv", ".html", ".md"):
            add(f, f.relative_to(preview).as_posix())
    for f in sorted((preview / "地标增建").glob("*")):
        if f.suffix in (".jar", ".md", ".html"):
            add(f, "可选/" + f.relative_to(preview).as_posix())
    with TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp)/"payload.zip"
        sums = {}
        with ZipFile(out, "x", compression=ZIP_DEFLATED, compresslevel=6) as z:
            for key, f in sorted(files.items()):
                data = portable(key, f)
                sums[key] = hashlib.sha256(data).hexdigest()
                z.writestr(key, data, compress_type=ZIP_STORED if f.suffix in (".jar", ".zip") else ZIP_DEFLATED)
            z.writestr("SHA256SUMS.txt", "".join(f"{v}  {k}\n" for k,v in sums.items()).encode("utf8"))
        with ZipFile(out) as z:
            if z.testzip() or len(z.namelist()) != len(files) + 1:
                raise ValueError("Corrupt archive")
            for name, digest in sums.items():
                if hashlib.sha256(z.read(name)).hexdigest() != digest:
                    raise ValueError(name)
        if dest.exists():
            raise FileExistsError(dest)
        out.rename(dest)
    print("PASS", len(files), "files", hashlib.sha256(dest.read_bytes()).hexdigest(), dest.name)


if __name__ == "__main__":
    main()
