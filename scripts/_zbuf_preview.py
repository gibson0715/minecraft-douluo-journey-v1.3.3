# -*- coding: utf-8 -*-
"""带 z-buffer 的体素模型渲染器（32×32 贴图 uv=像素坐标），用于检查新模型外观"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RP = HERE.parent / "resourcepack" / "Douluo_Gameplay"
OUT = HERE.parent / "renders"

# 顶点顺序: (x0,y0,z0)=0,(x1,y0,z0)=1,(x0,y1,z0)=2,(x0,y0,z1)=3,(x1,y1,z0)=4,(x1,y0,z1)=5,(x0,y1,z1)=6,(x1,y1,z1)=7
QUADS = {
    "north": ([1, 0, 2, 4], (0, 0, -1)),
    "south": ([5, 7, 6, 3], (0, 0, 1)),
    "west": ([0, 3, 6, 2], (-1, 0, 0)),
    "east": ([7, 5, 1, 4], (1, 0, 0)),
    "down": ([0, 1, 5, 3], (0, -1, 0)),
    "up": ([6, 7, 4, 2], (0, 1, 0)),
}


def rot_mat(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def render_zbuf(key, size=420, yaw=32, pitch=18, tex_dir="assets/douluo/textures/item"):
    m = json.loads((RP / "assets/douluo/models/item" / f"{key}.json").read_text(encoding="utf-8"))
    tex = Image.open(RP / tex_dir / f"{key}.png").convert("RGB")
    tw, th = tex.size
    ry, rx = rot_mat("y", yaw), rot_mat("x", pitch)
    view = rx @ ry
    tris = []
    allp = []
    for el in m["elements"]:
        x1, y1, z1 = el["from"]
        x2, y2, z2 = el["to"]
        if x2 < x1:
            x1, x2 = x2, x1
        if y2 < y1:
            y1, y2 = y2, y1
        if z2 < z1:
            z1, z2 = z2, z1
        corners = np.array([[x, y, z] for z in (z1, z2) for y in (y1, y2) for x in (x1, x2)], dtype=float)
        # 顶点索引 0:(x1? ) 重新按上面 QUADS 约定排列: 0(x1,y1,z1) 1(x2,y1,z1) 2(x1,y2,z1) 3(x1,y1,z2) 4(x2,y2,z1) 5(x2,y1,z2) 6(x1,y2,z2) 7(x2,y2,z2)
        corners = np.array([
            [x1, y1, z1], [x2, y1, z1], [x1, y2, z1], [x1, y1, z2],
            [x2, y2, z1], [x2, y1, z2], [x1, y2, z2], [x2, y2, z2],
        ], dtype=float)
        nmat = None
        if "rotation" in el:
            r = el["rotation"]
            o = np.array(r["origin"], dtype=float)
            R = rot_mat(r["axis"], r.get("angle", 0))
            corners = (corners - o) @ R.T + o
            nmat = R
        proj = (corners - np.array([8, 16, 8])) @ view.T
        allp.append(proj[:, :2])
        for fname, (idx, nrm) in QUADS.items():
            n = np.array(nrm, dtype=float)
            if nmat is not None:
                n = nmat @ n
            nv = view @ n
            if nv[2] <= 0.02:  # 背面剔除 (view 的 z 轴朝相机)
                continue
            col = tex.getpixel((int((tw - 1) * 0.5), int((th - 1) * 0.5)))
            tris.append((proj[idx, :2], proj[idx, 2], nv[2], fname, el))
    allp = np.vstack(allp)
    mn, mx = allp.min(axis=0), allp.max(axis=0)
    span = max(mx[0] - mn[0], mx[1] - mn[1], 1e-6)
    scale = (size - 30) / span
    cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    img = np.zeros((size, size, 3), dtype=np.float32)
    img[:] = (26, 30, 42)
    zbuf = np.full((size, size), -1e9, dtype=np.float32)

    def to_scr(p):
        return np.stack([size / 2 + (p[:, 0] - cx) * scale, size / 2 - (p[:, 1] - cy) * scale], axis=1)

    for pts2, pz, nvz, fname, el in tris:
        t = np.array([[0, 0, 0], [0, 32, 0], [32, 32, 0], [0, 0, 0]])  # placeholder
        # 贴图采样: 面中心颜色 + 轻微光照
        f = el["faces"][fname]
        uv = f["uv"]
        u = int(min(tw - 1, max(0, (uv[0] + uv[2]) / 2 / 16 * tw)))
        v = int(min(th - 1, max(0, (uv[1] + uv[3]) / 2 / 16 * th)))
        r, g, b = tex.getpixel((u, v))
        light = 0.62 + 0.38 * max(0.0, nvz)
        col = np.array([min(255, r * light), min(255, g * light), min(255, b * light)], dtype=np.float32)
        s = to_scr(pts2)
        for a, b_, c in ((0, 1, 2), (0, 2, 3)):
            x0, y0 = s[a]; x1_, y1_ = s[b_]; x2_, y2_ = s[c]
            z0, z1_, z2_ = pz[a], pz[b_], pz[c]
            minx = max(0, int(math.floor(min(x0, x1_, x2_))))
            maxx = min(size - 1, int(math.ceil(max(x0, x1_, x2_))))
            miny = max(0, int(math.floor(min(y0, y1_, y2_))))
            maxy = min(size - 1, int(math.ceil(max(y0, y1_, y2_))))
            if maxx < minx or maxy < miny:
                continue
            den = (y1_ - y2_) * (x0 - x2_) + (x2_ - x1_) * (y0 - y2_)
            if abs(den) < 1e-9:
                continue
            xs = np.arange(minx, maxx + 1) + 0.5
            ys = np.arange(miny, maxy + 1) + 0.5
            gx, gy = np.meshgrid(xs, ys)
            w0 = ((y1_ - y2_) * (gx - x2_) + (x2_ - x1_) * (gy - y2_)) / den
            w1 = ((y2_ - y0) * (gx - x2_) + (x0 - x2_) * (gy - y2_)) / den
            w2 = 1 - w0 - w1
            mask = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not mask.any():
                continue
            zz = w0 * z0 + w1 * z1_ + w2 * z2_
            sub = zbuf[miny:maxy + 1, minx:maxx + 1]
            upd = mask & (zz > sub)
            if upd.any():
                sub[upd] = zz[upd]
                img[miny:maxy + 1, minx:maxx + 1][upd] = col
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


if __name__ == "__main__":
    a = render_zbuf("boss_bi_dong", yaw=30)
    b = render_zbuf("boss_bi_dong", yaw=-28)
    c = render_zbuf("boss_bi_dong", yaw=150)
    sheet = Image.new("RGB", (420 * 3, 420), (18, 21, 30))
    sheet.paste(a, (0, 0)); sheet.paste(b, (420, 0)); sheet.paste(c, (840, 0))
    sheet.save(OUT / "v18_boss_bidong_preview.png")
    print("saved")