import re
p = r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters\douluo_seagod.snbt"
s = open(p, encoding="utf-8").read()
ids = re.findall(r'id: "(20000000000A[0-9A-F]+)"', s)
print("ids in file:", len(ids))
ms = list(re.finditer(r'\n[ \t]*\{\n[ \t]*id: "(20000000000A[0-9A-F]+)"', s))
print("starts:", len(ms), [m.group(1) for m in ms])
