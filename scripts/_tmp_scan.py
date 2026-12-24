import re, glob, os
s = set()
for f in glob.glob(r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters\*.snbt"):
    s.update(re.findall(r'type: "([a-z_]+)"', open(f, encoding="utf-8").read()))
print("task types:", sorted(s))
base = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\advancements\gameplay"
print("adv dirs:", sorted(os.listdir(base)))
print("god adv:", sorted(os.listdir(os.path.join(base, "god"))) if os.path.isdir(os.path.join(base, "god")) else "none")
print("shalu adv:", sorted(os.listdir(os.path.join(base, "shalu"))))
