import zipfile, shutil, json
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
SRC = ROOT / "work_gameplay" / "external_review_20261224" / "动作与纯粒子_解压" / "05_动作草稿" / "玩家动画"
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
out = ROOT / "work_gameplay" / "dist" / "Douluo_Motion.zip"
meta = {"pack": {"pack_format": 15, "description": "斗罗之旅 V1.3.3 | ACT-03 动作关键帧（160 招，playerAnimator）"}}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    z.writestr("pack.mcmeta", json.dumps(meta, ensure_ascii=False, indent=2))
    files = sorted((SRC / "assets" / "dl_motion" / "player_animation").glob("*.json"))
    assert len(files) == 160, len(files)
    for f in files:
        z.write(f, "assets/dl_motion/player_animation/" + f.name)
print("motion zip", out.stat().st_size, "entries", 161)
for dst_dir in [DIST / "resourcepacks", PROFILE / "resourcepacks"]:
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out, dst_dir / out.name)
for mods in [DIST / "mods", PROFILE / "mods"]:
    for m in ["player-animation-lib-fabric-1.0.2-rc1+1.20.jar", "combatroll-fabric-1.3.3+1.20.1.jar"]:
        shutil.copy2(ROOT / "work_gameplay" / "downloads" / m, mods / m)
        print("mod ->", mods, m)
# options.txt: enable Douluo_Motion.zip
for opt in [DIST / "options.txt", PROFILE / "options.txt"]:
    if opt.exists():
        t = opt.read_text(encoding="utf-8")
        if "file/Douluo_Motion.zip" not in t:
            import re
            m = re.search(r'resourcePacks:\[(.*?)\]', t)
            if m:
                t = t[:m.start(1)] + m.group(1).rstrip('"') + '","file/Douluo_Motion.zip"' + t[m.end(1):]
                opt.write_text(t, encoding="utf-8")
                print("options updated", opt)
        else:
            print("options already has motion", opt)
