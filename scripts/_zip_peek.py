import zipfile
from pathlib import Path
d = Path(r"D:\Users\32088\桌面\mc\work_gameplay\external_review_20261224")
for z in sorted(d.glob("*.zip")):
    with zipfile.ZipFile(z) as f:
        names = f.namelist()
        print("==", z.name, len(names), "entries")
        for n in names[:25]:
            print("   ", n, f.getinfo(n).file_size)
try:
    import openpyxl
    wb = openpyxl.load_workbook(d / "斗罗之旅_数值试算与对照.xlsx", read_only=True)
    print("== xlsx sheets:", wb.sheetnames)
except Exception as e:
    print("xlsx err", e)
