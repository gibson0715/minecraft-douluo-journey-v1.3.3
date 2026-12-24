import re, pathlib
d=pathlib.Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\boss\arena_wall")
hits=[]; total=0
for p in sorted(d.glob("*.mcfunction")):
    for ln,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
        m=re.search(r"run (fill|setblock) (-?\d+) (-?\d+) (-?\d+)(?: (-?\d+) (-?\d+) (-?\d+))? (minecraft:[a-z_]+)", line)
        if not m: continue
        total+=1
        x,y,z=map(int,m.group(2,3,4))
        if m.group(1)=="fill":
            x2,y2,z2=map(int,m.group(5,6,7))
            x0,x1=sorted((x,x2)); y0,y1=sorted((y,y2)); z0,z1=sorted((z,z2))
        else:
            x0=x1=x; y0=y1=y; z0=z1=z
        if x0<=0<=x1 and y0<=26<=y1 and z0<=76<=z1:
            hits.append((p.name,ln,line,m.group(8)))
print("total ops",total,"hits",len(hits))
for h in hits[:10]: print(h)
for p in sorted(d.glob("*.mcfunction")):
    for line in p.read_text(encoding="utf-8").splitlines():
        if " 26 " in line and (" 76 " in line or " 77 " in line or " 78 " in line):
            print(p.name, line[:170])
