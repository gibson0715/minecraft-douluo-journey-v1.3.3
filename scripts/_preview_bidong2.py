# -*- coding: utf-8 -*-
"""专用于 32×32 贴图的模型预览（uv 直接当像素坐标采样中心）"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RP = HERE.parent / "resourcepack" / "Douluo_Gameplay"
OUT = HERE.parent / "renders"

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


def render(key, size=380, yaw=32, pitch=20):
    m = json.loads((RP / "assets/douluo/models/item" / f"{key}.json").read_text(encoding="utf-8"))
    tex = Image.open(RP / "assets/douluo/textures/item" / f"{key}.png").convert("RGB")
    tw, th = tex.size
    ry, rx = rot_mat("y", yaw), rot_mat("x", pitch)
    view = rx @ ry
    tris, all_pts = [], []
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
            u = int(min(tw - 1, max(0, (uv[0] + uv[2]) / 2 / 32 * tw)))
            v = int(min(th - 1, max(0, (uv[1] + uv[3]) / 2 / 32 * th)))
            col = tex.getpixel((u, v))
            n = np.array(nrm, dtype=float)
            if "rotation" in el:
                n = rot_mat(el["rotation"]["axis"], el["rotation"].get("angle", 0)) @ n
            nv = view @ n
            shade = min(1.25, (0.55 + 0.45 * max(0.0, float(nv[1] * 0.5 + 0.5))) * 1.05)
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
    tris.sort(key=lambda t: t[0])
    for z, pts, col in tris:
        poly = [(size / 2 + (p[0] - cx) * scale, size / 2 - (p[1] - cy) * scale) for p in pts]
        d.polygon(poly, fill=col, outline=tuple(max(0, c - 28) for c in col))
    return img


if __name__ == "__main__":
    a = render("boss_bi_dong")
    b = render("boss_bi_dong", yaw=150)
    sheet = Image.new("RGB", (760, 380), (18, 21, 30))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (380, 0))
    sheet.save(OUT / "v18_boss_bidong_preview.png")
    print("saved")