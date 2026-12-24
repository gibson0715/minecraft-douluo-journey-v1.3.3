log = open(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\probe_v26b.log", encoding="utf-8", errors="replace").read().splitlines()
s=next(i for i,l in enumerate(log) if "@@B_START" in l)
e=next(i for i,l in enumerate(log) if "@@A_CNT" in l)
open("_seg_b2.txt","w",encoding="utf-8").write("\n".join(l[:240] for l in log[s:e+1]))
