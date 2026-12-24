from pathlib import Path
SK = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\skills")
n=0; dup=0
for f in SK.glob("w*_s*.mcfunction"):
    t=f.read_text(encoding="utf-8")
    t2=t.replace("] @s run damage @s", "] run damage @s")
    lines=[ln for ln in t2.splitlines()]
    out=[]; prev=None
    for ln in lines:
        if ln.strip()=="tag @s remove dl_caster" and prev=="tag @s remove dl_caster":
            dup+=1; continue
        out.append(ln); prev=ln.strip()
    t3="\n".join(out)+"\n"
    if t3!=t: f.write_text(t3,encoding="utf-8"); n+=1
print("fixed files",n,"dup removed",dup)
