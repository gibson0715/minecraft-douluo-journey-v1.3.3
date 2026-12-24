log = open(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\probe_v26c.log", encoding="utf-8", errors="replace").read().splitlines()
s=next((i for i,l in enumerate(log) if "@@C_START" in l), 0)
out=[l[:210] for l in log[s:] if ("@@" in l or "HAS_" in l or "entity data" in l or "Killed" in l or "logged in" in l or "error" in l.lower())]
open("_seg_c.txt","w",encoding="utf-8").write("\n".join(out))
