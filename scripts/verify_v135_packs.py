# -*- coding: utf-8 -*-
from pathlib import Path
import hashlib, zipfile, json
ROOT = Path(r"D:\Users\32088\桌面\mc")
for n in ["渐渐的斗罗之旅V1.3.5测试版.mrpack", "渐渐的斗罗之旅V1.3.5测试版-PCL.zip"]:
    p = ROOT / n
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    with zipfile.ZipFile(p) as z:
        bad = z.testzip()
        names = z.namelist()
        print(n, p.stat().st_size, h.hexdigest(), "entries=" + str(len(names)), "testzip=" + str(bad))
        if n.endswith(".mrpack"):
            idx = json.loads(z.read("modrinth.index.json"))
            print("  index versionId=", idx["versionId"], "deps=", idx["dependencies"])
        else:
            assert "mods/douluo-ui-1.18.0.jar" in names
            assert "说明文档/README.md" in names
            assert "斗罗大陆_V1.3.4完整说明文档.md" not in names
            print("  PCL top-level docs:", sorted(x for x in names if x.startswith("说明文档/"))[:14])