import re, io
log = open(r"D:\Users\32088\桌面\mc\work_gameplay\server_test\probe_v26.log", encoding="utf-8", errors="replace").read().splitlines()
out=[]
tag=None
for l in log:
    m = re.search(r"@@(CNT|GET) (\S+)", l)
    if m: tag=m.group(2); continue
    if "@@T" in l and ("BEGIN" in l or "END" in l): out.append("== "+l.split("] ")[-1]); tag=None; continue
    if "@@P " in l: tag="P"+l.split("@@P ")[-1]; continue
    if "[dl-boss]" in l: out.append("BOSS "+l.split("[dl-boss] ")[-1]); continue
    if "Applied" in l or "Killed" in l or "No entity" in l or "Test failed" in l or "Failed" in l or "Couldn't" in l or "Exception" in l or "Unknown" in l:
        out.append("   "+l[:170]); continue
    if tag and ("#c has" in l or "#bx has" in l or "#bz has" in l or "entity data" in l or "CustomModelData" in l):
        s=l.split("]: ")[-1]
        out.append(f"  [{tag}] {s[:260]}")
print("\n".join(out))
