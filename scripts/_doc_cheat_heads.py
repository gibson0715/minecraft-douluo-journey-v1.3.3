from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\斗罗大陆_V1.3.3完整说明文档.md")
lines = p.read_text(encoding="utf-8").splitlines()
for i in range(1150, 2645):
    l = lines[i]
    if l.startswith("#### ") or l.startswith("##### "):
        print(i+1, l[:100])
