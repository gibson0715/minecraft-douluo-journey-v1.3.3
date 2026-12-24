p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\_dbg_hr.py"
s = open(p, encoding="utf-8").read()
s = s.replace('print("TAGS>", l[-200:])', 'print("TAGS>", l[-200:]) if "Server thread" in l else None')
s = s.replace('print("DIM>", l[-120:])', 'print("DIM>", l[-160:]) if "Server thread" in l else None')
s = s.replace('print("SEL>", l[-140:])', 'print("SEL>", l[-160:]) if "Server thread" in l else None')
s = s.replace('print("POS>", l[-160:])', 'print("POS>", l[-160:]) if "Server thread" in l else None')
s = s.replace('print("ENTRY>", l[-200:])', 'print("ENTRY>", l[-200:]) if "Server thread" in l else None')
s = s.replace('print("TAGS2>", l[-220:])', 'print("TAGS2>", l[-220:]) if "Server thread" in l else None')
open(p, "w", encoding="utf-8").write(s)
