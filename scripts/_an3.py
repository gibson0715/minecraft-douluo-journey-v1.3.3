log = open(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\probe_v26b.log", encoding="utf-8", errors="replace").read().splitlines()
out=[l[:230] for l in log if ("@@" in l or "entity data" in l or "Killed" in l or "Applied" in l or "Teleported" in l or "Test" in l or "#c has" in l or "has " in l)]
open("_seg_b.txt","w",encoding="utf-8").write("\n".join(out))
