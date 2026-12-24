import re
from pathlib import Path
D = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\skills")
rows=[]
for f in sorted(D.glob("w*_s*.mcfunction")):
    m=re.match(r"w(\d+)_s(\d+)", f.stem)
    if not m: continue
    wid,slot=int(m.group(1)),int(m.group(2))
    vals=[]
    for line in f.read_text(encoding="utf-8").splitlines():
        mm=re.search(r"run damage @s ([0-9.]+) ", line)
        if mm: vals.append(float(mm.group(1)))
    rows.append((wid,slot,len(vals),vals,f.name))
for wid in range(1,17):
    r=[x for x in rows if x[0]==wid]
    print("w%d:"%wid, "; ".join("s%d[%d] max=%s all=%s"%(x[1],x[2],max(x[3]) if x[3] else "-", x[3]) for x in r))
print("total files",len(rows),"multi-dmg skills",sum(1 for x in rows if x[2]>1),"no-dmg",sum(1 for x in rows if x[2]==0))
