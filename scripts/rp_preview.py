# -*- coding: utf-8 -*-
"""将资源包 3D 模型 JSON 软件渲染成拼版预览图，用于自检外观。"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RP = HERE.parent / "resourcepack" / "Douluo_Gameplay"
OUT = HERE.parent / "renders"
OUT.mkdir(exist_ok=True)

FACES = {
    "north": ([0, 3, 2, 1], (0, 0, -1)),
    "south": ([4, 5, 6, 7], (0, 0, 1)),
    "west": ([0, 4, 7, 3], (-1, 0, 0)),
    "east": ([1, 2, 6, 5], (1, 0, 0)),
    "down": ([0, 1, 5, 4], (0, -1, 0)),
    "up": ([3, 7, 6, 2], (0, 1, 0)),
}


def rot_mat(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def render_model(key, size=360, yaw=35, pitch=22):
    m = json.loads((RP / "assets" / "douluo" / "models" / "item" / f"{key}.json").read_text(encoding="utf-8"))
    tex = Image.open(RP / "assets" / "douluo" / "textures" / "item" / f"{key}.png").convert("RGB")
    tw, th = tex.size

    def swatch_color(uv):
        u = int((uv[0] + uv[2]) / 32 * tw)
        v = int((uv[1] + uv[3]) / 32 * th)
        u = max(0, min(tw - 1, u))
        v = max(0, min(th - 1, v))
        return tex.getpixel((u, v))

    ry = rot_mat("y", yaw)
    rx = rot_mat("x", pitch)
    view = rx @ ry
    tris = []
    all_pts = []
    for el in m["elements"]:
        x1, y1, z1 = el["from"]
        x2, y2, z2 = el["to"]
        corners = np.array([[x, y, z] for x in (x1, x2) for y in (y1, y2) for z in (z1, z2)], dtype=float)
        if "rotation" in el:
            r = el["rotation"]
            o = np.array(r["origin"], dtype=float)
            R = rot_mat(r["axis"], r.get("angle", 0))
            corners = (corners - o) @ R.T + o
        proj = (corners - np.array([8, 8, 8])) @ view.T
        all_pts.append(proj)
        for fname, (idx, nrm) in FACES.items():
            f = el["faces"][fname]
            uv = f["uv"]
            col = swatch_color(uv)
            n = np.array(nrm, dtype=float)
            if "rotation" in el:
                n = rot_mat(el["rotation"]["axis"], el["rotation"].get("angle", 0)) @ n
            nv = view @ n
            shade = 0.55 + 0.45 * max(0.0, float(nv[1] * 0.5 + 0.5))
            # 光照修正
            shade = min(1.25, shade * 1.05)
            col = tuple(min(255, int(c * shade)) for c in col)
            pts = proj[idx]
            tris.append((float(pts[:, 2].mean()), pts[:, :2], col))
    allp = np.vstack(all_pts)
    mn, mx = allp.min(axis=0), allp.max(axis=0)
    span = max(mx[0] - mn[0], mx[1] - mn[1], 1e-6)
    scale = (size - 40) / span
    cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    img = Image.new("RGB", (size, size), (26, 30, 42))
    d = ImageDraw.Draw(img)
    # 背景网格
    for g in range(0, size, 30):
        d.line([(g, 0), (g, size)], fill=(32, 37, 52))
        d.line([(0, g), (size, g)], fill=(32, 37, 52))
    tris.sort(key=lambda t: t[0])
    for z, pts, col in tris:
        poly = [(size / 2 + (p[0] - cx) * scale, size / 2 - (p[1] - cy) * scale) for p in pts]
        d.polygon(poly, fill=col, outline=tuple(max(0, c - 28) for c in col))
    return img


def contact_sheet(keys, out_name, cols=4, size=320):
    rows = (len(keys) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * size, rows * (size + 24)), (18, 21, 30))
    d = ImageDraw.Draw(sheet)
    for i, key in enumerate(keys):
        img = render_model(key, size=size)
        cx, cy = (i % cols) * size, (i // cols) * (size + 24)
        sheet.paste(img, (cx, cy))
        d.text((cx + 8, cy + size + 4), key, fill=(230, 230, 240))
    p = OUT / out_name
    sheet.save(p)
    return p


if __name__ == "__main__":
    a = contact_sheet([f"wuhun_{i}" for i in range(1, 9)], "v9_wuhun_sheet1.png")
    b = contact_sheet([f"wuhun_{i}" for i in range(9, 17)], "v9_wuhun_sheet2.png")
    c = contact_sheet([f"boss_{i}" for i in range(1, 5)], "v9_boss_sheet.png", cols=2, size=380)
    print(a, b, c)