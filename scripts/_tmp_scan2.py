import glob, os, re
tr = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\train"
print("qt:", sorted([os.path.basename(x)[:-11] for x in glob.glob(os.path.join(tr, "qt_exp_*.mcfunction"))]))
ids = set()
for f in glob.glob(r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters\*.snbt"):
    ids.update(re.findall(r'id: "([0-9A-F]+)"', open(f, encoding="utf-8").read()))
print("chapter ids:", sorted([i for i in ids if i.startswith("1000")]))
print("max 5.. ids:", sorted([i for i in ids if i.startswith("500000000000")])[-12:])
print("2000A:", sorted([i for i in ids if i.startswith("20000000000A")]))
print("count ids", len(ids))
rw = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\rewards"
print("rewards:", sorted([os.path.basename(x)[:-11] for x in glob.glob(os.path.join(rw, "*.mcfunction"))]))
