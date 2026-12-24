p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\_v132_quests.py"
s = open(p, encoding="utf-8").read()
old = """for m in re.finditer(r'\\n[ \\t]*\\{\\n[ \\t]*id: "(20000000000A000[1-9A-B])".*?\\n[ \\t]*\\},\\n', old_sg, re.S):"""
new = """for m in re.finditer(r'\\n[ \\t]*\\{\\n[ \\t]*id: "(20000000000A000[1-9A-B])".*?\\n[ \\t]*\\},?(?=\\n)', old_sg, re.S):"""
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("ok")
