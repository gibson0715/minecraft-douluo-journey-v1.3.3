# -*- coding: utf-8 -*-
from pathlib import Path
import zipfile, hashlib
ROOT = Path(r"D:\Users\32088\桌面\mc")
SRC = ROOT / "说明文档"
OUT = ROOT / "work_gameplay" / "dist" / "douluo-journey-V1.3.5-docs.zip"
OUT.parent.mkdir(parents=True, exist_ok=True)
if OUT.exists():
    OUT.unlink()
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(SRC.rglob("*")):
        if p.is_file():
            z.write(p, "说明文档/" + p.relative_to(SRC).as_posix())
h = hashlib.sha256(OUT.read_bytes()).hexdigest()
print(OUT.name, OUT.stat().st_size, h, "entries", len(zipfile.ZipFile(OUT).namelist()))