import re
from pathlib import Path
CH = Path(r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters")
rows = []
for q in sorted(CH.glob("*.snbt")):
    t = q.read_text(encoding="utf-8")
    title = re.search(r'title: "([^"]+)"', t).group(1)
    order = int(re.search(r"order_index: (\d+)", t).group(1))
    n = len(re.findall(r'\n\t\t\tid: "[0-9A-F]+",\n\t\t\t(?:title|icon)', t))
    rows.append((order, title, n, q.name))
for r in sorted(rows):
    print(r)
