p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\_scan_bridge.py"
s = open(p, encoding="utf-8").read()
s = s.replace("return nbtlib.load(io.BytesIO(data))", "return nbtlib.File.parse(io.BytesIO(data))")
open(p, "w", encoding="utf-8").write(s)
