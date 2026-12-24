import sys, math, json
sys.path.insert(0, r"D:\Users\32088\桌面\mc\work_gameplay\scripts")
import numpy as np
from PIL import Image
import _preview_bidong2 as P
RP = P.RP
m = json.loads((RP / "assets/douluo/models/item/boss_bi_dong.json").read_text(encoding="utf-8"))
tex = Image.open(RP / "assets/douluo/textures/item/boss_bi_dong.png").convert("RGB")
ry, rx = P.rot_mat("y", 32), P.rot_mat("x", 20)
view = rx @ ry
rows=[]
for i, el in enumerate(m["elements"]):
    for fname,(idx,nrm) in P.FACES.items():
        f = el["faces"][fname]; uv=f["uv"]
        col = tex.getpixel((int((uv[0]+uv[2])/2), int((uv[1]+uv[3])/2)))
        rows.append((i, fname, uv[0], col))
from collections import Counter
print(Counter((r[2], r[3]) for r in rows))
