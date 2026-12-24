import zipfile
from pathlib import Path
d = Path(r"D:\Users\32088\桌面\mc\work_gameplay\external_review_20261224")
with zipfile.ZipFile(d / "斗罗之旅-V1.3.2-战斗平衡与迭代建议.zip") as f:
    f.extractall(d / "战斗平衡与迭代建议_解压")
print("ok")
p = d / "战斗平衡与迭代建议_解压" / "七杀剑对胡列娜复盘.md"
print(p.read_text(encoding="utf-8")[:9000])
