from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\斗罗大陆_V1.3.3完整说明文档.md")
lines = p.read_text(encoding="utf-8").splitlines()
print("lines", len(lines))
for i, l in enumerate(lines, 1):
    if l.startswith("#") and len(l) - len(l.lstrip("#")) <= 3:
        print(i, l[:100])
