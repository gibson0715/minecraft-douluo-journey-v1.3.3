import json, time, zipfile
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
MR = ROOT / "渐渐的斗罗之旅V1.3.3测试版.mrpack"
with zipfile.ZipFile(MR) as z:
    names = set(z.namelist())
    for req in ["overrides/mods/douluo-ui-1.17.1.jar", "overrides/mods/player-animation-lib-fabric-1.0.2-rc1+1.20.jar",
                "overrides/mods/combatroll-fabric-1.3.3+1.20.1.jar", "overrides/resourcepacks/Douluo_Motion.zip",
                "overrides/斗罗大陆_V1.3.3完整说明文档.md"]:
        print("HAS" if req in names else "MISSING", req)
    print("index name:", json.loads(z.read("modrinth.index.json"))["name"])
OUT = ROOT / "渐渐的斗罗之旅V1.3.3测试版-PCL.zip"
TMP = OUT.with_suffix(".zip.tmp")
t0=time.time(); n=0
with zipfile.ZipFile(TMP, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
    for p in sorted(DIST.rglob("*")):
        if not p.is_file(): continue
        if p.name == "desktop.ini" or p.name.startswith(".") or p.name.endswith(".bak_title"): continue
        z.write(p, p.relative_to(DIST).as_posix()); n += 1
TMP.replace(OUT)
print("PCL DONE", OUT.name, OUT.stat().st_size, "files", n, round(time.time()-t0,1))
