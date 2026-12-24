log = open(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\probe_v26.log", encoding="utf-8", errors="replace").read().splitlines()
out=[]
s=next(i for i,l in enumerate(log) if "@@T2_BEGIN" in l)
e=next(i for i,l in enumerate(log) if "@@T5_END" in l)
for l in log[s:e+1]:
    out.append(l[:200])
open("_seg.txt","w",encoding="utf-8").write("\n".join(out))
