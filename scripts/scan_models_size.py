import json, os, glob
from PIL import Image
root = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\assets\douluo"
models = os.path.join(root, "models", "item")
tex = os.path.join(root, "textures", "item")
rows = []
for f in glob.glob(os.path.join(models, "*.json")):
    name = os.path.basename(f)[:-5]
    if name.startswith("bfx_") or name.startswith("fx_"):
        continue
    try:
        j = json.load(open(f, encoding="utf-8"))
    except Exception as e:
        rows.append((name, "ERR", str(e)[:40])); continue
    els = j.get("elements", [])
    mn = [999, 999, 999]; mx = [-999, -999, -999]
    for e in els:
        a = e.get("from", [0,0,0]); b = e.get("to", [0,0,0])
        for i in range(3):
            mn[i] = min(mn[i], a[i], b[i]); mx[i] = max(mx[i], a[i], b[i])
    # texture avg color
    tname = None
    for k, v in j.get("textures", {}).items():
        tname = v; break
    avg = None
    if tname:
        tp = os.path.join(root, "textures", tname.replace("douluo:", "") + ".png")
        if os.path.exists(tp):
            im = Image.open(tp).convert("RGBA")
            im2 = im.resize((1,1))
            r,g,b,a = im2.getpixel((0,0))
            avg = f"#{r:02x}{g:02x}{b:02x}"
    rows.append((name, len(els), f"size=({mx[0]-mn[0]:.0f},{mx[1]-mn[1]:.0f},{mx[2]-mn[2]:.0f}) y=[{mn[1]:.0f},{mx[1]:.0f}] tex={tname} {avg}"))
for r in sorted(rows):
    print(r[0], r[1], r[2] if len(r)>2 else "")
