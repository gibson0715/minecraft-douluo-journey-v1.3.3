import zipfile
from pathlib import Path
d = Path(r"D:\Users\32088\桌面\mc\work_gameplay\external_review_20261224")
z = d / "斗罗之旅_V1.3.2_数值调整方案_作者参考.zip"
out = d / "数值调整方案_解压"
with zipfile.ZipFile(z) as f:
    f.extractall(out)
print("extracted")
for p in [out / "00_给作者的反馈.txt", out / "使用说明.md"]:
    print("\n=====", p.name, "=====")
    print(p.read_text(encoding="utf-8", errors="replace")[:4000])
