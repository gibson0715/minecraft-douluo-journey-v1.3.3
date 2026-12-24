import zipfile
from pathlib import Path
src = Path(r"D:\Program Files (x86)\Tencent\xwechat_files\wxid_bto0k1zfk5p322_a4c9\msg\file\2026-12\斗罗之旅_V1.3.2_动作与纯粒子_作者参考.zip")
out = Path(r"D:\Users\32088\桌面\mc\work_gameplay\external_review_20261224\动作与纯粒子_解压")
print("exists", src.exists(), "size", src.stat().st_size if src.exists() else 0)
with zipfile.ZipFile(src) as f:
    bad = f.testzip()
    print("testzip", bad, "entries", len(f.namelist()))
    for i in f.infolist()[:120]:
        print(f"{i.file_size:>10}  {i.filename}")
    f.extractall(out)
print("extracted to", out)
