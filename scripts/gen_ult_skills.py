# -*- coding: utf-8 -*-
"""v29：为 16 武魂 × 第 5~10 魂技（96 个）各生成一套独立的多元素 3D 精模与专属贴图。

- 每个魂技一个唯一模型 `ult_fx_<wid>_<slot>.json`（20~60 个元素，非平面贴片）
- 每个魂技一张唯一 64x64 程序化贴图 `ult_fx_<wid>_<slot>.png`
- 注册到 minecraft:item/amethyst_shard 的 CustomModelData 8000 段：
    cmd(wid, slot) = 8000 + wid*100 + (slot-5)*10 + 1   （8101 .. 9611）
- 重建资源包 zip 并同步正式实例 / 导出目录 / 测试服
"""
import json
import math
import random
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from dl_data import WUHUN_BY_ID

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
RP = GAMEPLAY / "resourcepack" / "Douluo_Gameplay"
TEX_DIR = RP / "assets" / "douluo" / "textures" / "item"
MODEL_DIR = RP / "assets" / "douluo" / "models" / "item"
AMI = RP / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
ZIP_DIST = GAMEPLAY / "dist" / "Douluo_Gameplay.zip"
SYNC_DIRS = [
    Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆\resourcepacks") / "Douluo_Gameplay.zip",
    ROOT / "渐渐的斗罗之旅1.10测试版" / "resourcepacks" / "Douluo_Gameplay.zip",
    GAMEPLAY / "server_test" / "Douluo_Gameplay.zip",
]

CMD_BASE = 8000


def cmd_of(wid, slot):
    return CMD_BASE + wid * 100 + (slot - 5) * 10 + 1


# ============================================================ 贴图
SLOT_ACCENT = {
    5: (255, 255, 255), 6: (120, 220, 255), 7: (255, 214, 96),
    8: (205, 128, 255), 9: (255, 92, 92), 10: (255, 244, 196),
}


def make_texture(wid, slot):
    w = WUHUN_BY_ID[wid]
    r, g, b = [int(c * 255) for c in w["color"]]
    ar, ag, ab = SLOT_ACCENT[slot]
    rng = np.random.default_rng(1000 + wid * 37 + slot * 101)
    yy, xx = np.mgrid[0:64, 0:64].astype(np.float32) / 63.0
    dx, dy = xx - 0.5, yy - 0.5
    rr = np.sqrt(dx * dx + dy * dy) * 2.0
    glow = np.clip(1.0 - rr, 0.0, 1.0) ** 1.6
    vein = 0.5 + 0.5 * np.sin((xx * 3.1 + yy * 2.3) * (6 + wid % 5) + rng.random() * 6.28)
    base = np.stack([
        r * (0.35 + 0.65 * vein) + ar * glow * 0.75,
        g * (0.35 + 0.65 * vein) + ag * glow * 0.75,
        b * (0.35 + 0.65 * vein) + ab * glow * 0.75,
    ], axis=-1)
    pat = (wid * 6 + slot) % 6
    if pat == 0:  # 斜向能量条纹
        stripe = (np.sin((xx + yy) * 46.0) > 0.72).astype(np.float32)
        base += stripe[..., None] * np.array([ar, ag, ab], dtype=np.float32) * 0.55
    elif pat == 1:  # 鳞片
        sc = np.sin(xx * 50.0) * np.sin(yy * 50.0)
        base += np.clip(sc, 0, 1)[..., None] * np.array([ar, ag, ab], dtype=np.float32) * 0.5
    elif pat == 2:  # 符文方格
        grid = ((np.floor(xx * 8) + np.floor(yy * 8)) % 2).astype(np.float32)
        base += grid[..., None] * np.array([ar, ag, ab], dtype=np.float32) * 0.28
    elif pat == 3:  # 放射花瓣
        ang = np.arctan2(dy, dx)
        pet = 0.5 + 0.5 * np.cos(ang * (6 + slot % 4))
        base *= (0.72 + 0.4 * pet)[..., None]
        base += (pet ** 3)[..., None] * np.array([ar, ag, ab], dtype=np.float32) * 0.35
    elif pat == 4:  # 裂纹闪电
        crack = np.abs(np.sin(xx * 19.0 + np.sin(yy * 17.0) * 2.4)) < 0.10
        base += crack[..., None].astype(np.float32) * np.array([255, 255, 255], dtype=np.float32) * 0.55
    else:  # 星芒
        core = (rr < 0.34).astype(np.float32) + np.clip(1.0 - np.abs(dx) * 28, 0, 1) + np.clip(1.0 - np.abs(dy) * 28, 0, 1)
        base += np.clip(core, 0, 1)[..., None] * np.array([ar, ag, ab], dtype=np.float32) * 0.6
    # 细噪点 + 中心高光
    base += rng.normal(0, 10, base.shape)
    base += (glow ** 3)[..., None] * 70
    arr = np.clip(base, 0, 255).astype(np.uint8)
    alpha = np.full((64, 64, 1), 255, dtype=np.uint8)
    im = Image.fromarray(np.concatenate([arr, alpha], axis=-1), "RGBA")
    # 发光描边
    edge = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(edge)
    d.rectangle([1, 1, 62, 62], outline=(255, 255, 255, 235), width=2)
    im = Image.alpha_composite(im, edge)
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    return im


# ============================================================ 模型元素工具
def add(e, a, b, c, d, h, g, uv=None, rot=None, rnd=None):
    """元素盒：from (a,b,c) -> to (d,h,g)。"""
    x0, x1 = sorted((a, d))
    y0, y1 = sorted((b, h))
    z0, z1 = sorted((c, g))
    x0 = max(-16.0, min(32.0, x0))
    x1 = max(-16.0, min(32.0, x1))
    y0 = max(-16.0, min(32.0, y0))
    y1 = max(-16.0, min(32.0, y1))
    z0 = max(-16.0, min(32.0, z0))
    z1 = max(-16.0, min(32.0, z1))
    if uv is None:
        uv = [0, 0, 16, 16] if max(x1 - x0, y1 - y0, z1 - z0) >= 4 else [8, 8, 16, 16]
    el = {
        "from": [round(x0, 2), round(y0, 2), round(z0, 2)],
        "to": [round(x1, 2), round(y1, 2), round(z1, 2)],
        "faces": {k: {"uv": uv, "texture": "#0"} for k in ("north", "south", "east", "west", "up", "down")},
    }
    if rot:
        el["rotation"] = {"origin": [8, 8, 8], "axis": rot[0], "angle": rot[1]}
    e.append(el)


def ring(e, r=6.0, y=2.0, thick=0.7, vh=0.7, n=16, cx=8.0, cz=8.0):
    for i in range(n):
        a = 2 * math.pi * i / n
        x = cx + r * math.cos(a)
        z = cz + r * math.sin(a)
        add(e, x - 0.55, y - vh / 2, z - 0.55, x + 0.55, y + vh / 2, z + 0.55, uv=[0, 0, 8, 8])


def vring(e, r=6.0, cy=8.0, thick=0.7, n=16, rot=None):
    for i in range(n):
        a = 2 * math.pi * i / n
        x = 8 + r * math.cos(a)
        yy = cy + r * math.sin(a)
        add(e, x - 0.55, yy - 0.55, 8 - thick / 2, x + 0.55, yy + 0.55, 8 + thick / 2, uv=[0, 0, 8, 8], rot=rot)


def orb(e, cx=8.0, cy=8.0, cz=8.0, r=1.8, shells=2):
    add(e, cx - r, cy - r, cz - r, cx + r, cy + r, cz + r)
    for k in range(1, shells + 1):
        rr = r + k * 0.9
        add(e, cx - rr, cy - 0.35, cz - 0.35, cx + rr, cy + 0.35, cz + 0.35, uv=[0, 0, 8, 8])
        add(e, cx - 0.35, cy - rr, cz - 0.35, cx + 0.35, cy + rr, cz + 0.35, uv=[0, 0, 8, 8])
        add(e, cx - 0.35, cy - 0.35, cz - rr, cx + 0.35, cy + 0.35, cz + rr, uv=[0, 0, 8, 8])


def spire(e, x=8.0, z=8.0, y0=0.0, y1=12.0, base=1.6, steps=4, rot=None):
    h = (y1 - y0) / steps
    for i in range(steps):
        w = base * (1.0 - i / steps) + 0.25
        add(e, x - w, y0 + i * h, z - w, x + w, y0 + (i + 1) * h, z + w, uv=[8, 0, 16, 8], rot=rot)


def spikes(e, n=8, r=5.0, y=0.0, h=4.0, base=1.0, cx=8.0, cz=8.0):
    for i in range(n):
        a = 2 * math.pi * i / n
        x = cx + r * math.cos(a)
        z = cz + r * math.sin(a)
        spire(e, x, z, y, y + h, base, 3)


def blade(e, angle=0.0, y=8.0, length=12.0, w=1.2, cx=8.0, cz=8.0, z=8.0):
    """沿 X 方向拉长、绕 Z 轴旋转 angle 的剑刃。"""
    add(e, cx - length / 2, y - w / 2, z - w / 2, cx + length / 2, y + w / 2, z + w / 2,
        uv=[0, 0, 16, 4], rot=("z", angle))


def sword(e, y0=0.0, y1=13.0, w=1.4, guard=3.0, z=8.0, rot=None, blade_len=None):
    top = blade_len if blade_len else y1
    add(e, 8 - w / 2, y0 + 2.6, z - w / 2, 8 + w / 2, top, z + w / 2, uv=[0, 0, 4, 16], rot=rot)
    add(e, 8 - w / 2, top, z - w / 2, 8 + w / 2, top + 1.4, z + w / 2, uv=[8, 8, 12, 16], rot=rot)
    add(e, 8 - guard, y0 + 2.0, z - w / 2, 8 + guard, y0 + 2.8, z + w / 2, uv=[0, 0, 16, 4], rot=rot)
    add(e, 7.4, y0, z - 0.5, 8.6, y0 + 2.0, z + 0.5, uv=[0, 0, 4, 4], rot=rot)


def hammer(e, cy=8.0, handle=11.0, head_w=10.0, head_h=3.4, head_d=4.6,
           hx=2.0, hx2=12.0, y_top=10.0, studs=2, rot=None):
    add(e, 8 - 0.9, 0, 8 - 0.9, 8 + 0.9, handle, 8 + 0.9,
        uv=[0, 0, 4, 16], rot=rot)
    add(e, 8 - head_w / 2, y_top, 8 - head_d / 2, 8 + head_w / 2, y_top + head_h, 8 + head_d / 2,
        uv=[0, 0, 16, 8], rot=rot)
    add(e, 8 - head_w / 2 - 0.8, y_top - 0.5, 8 - head_d / 2 - 0.7, 8 - head_w / 2 + 0.4, y_top + head_h + 0.5, 8 + head_d / 2 + 0.7,
        uv=[8, 0, 16, 8], rot=rot)
    add(e, 8 + head_w / 2 - 0.4, y_top - 0.5, 8 - head_d / 2 - 0.7, 8 + head_w / 2 + 0.8, y_top + head_h + 0.5, 8 + head_d / 2 + 0.7,
        uv=[8, 0, 16, 8], rot=rot)
    for i in range(studs):
        sx = hx + (hx2 - hx) * (i / max(1, studs - 1) if studs > 1 else 0.5)
        add(e, sx - 0.6, y_top + head_h, 7.2, sx + 0.6, y_top + head_h + 1.3, 8.8, uv=[8, 8, 16, 16], rot=rot)
    add(e, 6.6, 0, 6.6, 9.4, 1.6, 9.4, uv=[0, 0, 8, 8], rot=rot)


def wings(e, span=7.0, layers=5, y=9.0, side=1, tilt=22.5):
    for i in range(layers):
        t = i / max(1, layers - 1)
        yy = y + 2.4 - t * 5.0
        ln = 3.0 + t * span
        zz = 8 + (t - 0.5) * 2.2
        ang = side * (tilt if i % 2 == 0 else 45)
        add(e, 8 + side * 0.8, yy - 0.5, zz - 0.55,
            8 + side * (0.8 + ln), yy + 0.55, zz + 0.55,
            uv=[0, 0, 16, 4],
            rot=("z", ang))


def petals(e, n=12, r=6.0, y=4.0, size=2.6, inner=False, tilt=22.5):
    for i in range(n):
        a = 2 * math.pi * i / n + (math.pi / n if inner else 0)
        x = 8 + r * math.cos(a)
        z = 8 + r * math.sin(a)
        yy = y + (1.6 if i % 2 else -0.6)
        add(e, x - size / 2, yy - 0.35, z - size / 2, x + size / 2, yy + 0.35, z + size / 2,
            uv=[0, 0, 8, 8], rot=("y", 22.5 if i % 2 else -22.5))
        add(e, x - 0.3, yy + 0.35, z - 0.3, x + 0.3, yy + 1.8, z + 0.3, uv=[8, 8, 16, 16])


def spiral(e, r0=1.5, r1=6.5, turns=2.0, y0=2.0, y1=12.0, n=28, thick=0.45):
    for i in range(n):
        t = i / (n - 1)
        a = 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        x = 8 + r * math.cos(a)
        z = 8 + r * math.sin(a)
        yy = y0 + (y1 - y0) * t
        add(e, x - thick, yy - thick, z - thick, x + thick, yy + thick, z + thick, uv=[8, 0, 16, 8])


def chain(e, y0=2.0, y1=14.0, n=7, x=8.0, z=8.0, w=0.9):
    for i in range(n):
        yy = y0 + (y1 - y0) * i / max(1, n - 1)
        ww = w if i % 2 == 0 else w * 1.7
        add(e, x - ww, yy, z - 0.5, x + ww, yy + (y1 - y0) / n, z + 0.5, uv=[0, 0, 8, 8],
            rot=("y", 22.5 if i % 2 else -22.5))


def serpents(e, r=3.4, y0=2.0, y1=13.0, n=16, head=True):
    for i in range(n):
        t = i / (n - 1)
        a = t * math.pi * 2.8
        rr = r * (1.0 - 0.45 * t)
        x = 8 + rr * math.cos(a)
        z = 8 + rr * math.sin(a)
        yy = y0 + (y1 - y0) * t
        s = 1.25 - 0.45 * t
        add(e, x - s, yy - 0.55, z - s, x + s, yy + 0.55, z + s, uv=[0, 0, 16, 8])
    if head:
        hx, hy, hz = 8.0, y1 + 0.6, 8.0
        add(e, hx - 1.7, hy - 1.1, hz - 1.7, hx + 1.7, hy + 1.1, hz + 1.7, uv=[0, 0, 16, 16])
        add(e, hx - 1.0, hy - 1.9, hz - 1.0, hx + 1.0, hy - 1.1, hz + 1.0, uv=[8, 0, 16, 8])
        add(e, hx - 2.2, hy + 0.3, hz - 1.3, hx - 1.3, hy + 1.5, hz - 0.5, uv=[0, 0, 8, 8])
        add(e, hx + 1.3, hy + 0.3, hz - 1.3, hx + 2.2, hy + 1.5, hz - 0.5, uv=[0, 0, 8, 8])


def dragon_head(e, y=8.0, scale=1.0, z=8.0):
    s = scale
    add(e, 8 - 2.2 * s, y - 1.8 * s, z - 3.0 * s, 8 + 2.2 * s, y + 1.8 * s, z + 1.0 * s, uv=[0, 0, 16, 16])
    add(e, 8 - 1.6 * s, y - 1.4 * s, z - 5.0 * s, 8 + 1.6 * s, y + 0.8 * s, z - 3.0 * s, uv=[0, 0, 16, 8])
    add(e, 8 - 1.1 * s, y - 2.2 * s, z - 4.2 * s, 8 + 1.1 * s, y - 1.4 * s, z - 3.2 * s, uv=[8, 0, 16, 8])
    for sx in (-1, 1):
        add(e, 8 + sx * 1.6 * s - 0.5 * s, y + 1.6 * s, z - 1.2 * s,
            8 + sx * 1.6 * s + 0.5 * s, y + 3.6 * s, z + 0.2 * s, uv=[0, 0, 8, 8],
            rot=("z", -22.5 if sx > 0 else 22.5))
        add(e, 8 + sx * 0.9 * s, y + 0.3 * s, z - 3.3 * s,
            8 + sx * 0.9 * s + 0.5 * s, y + 0.9 * s, z - 2.9 * s, uv=[8, 8, 16, 16])


def tiger_head(e, y=8.0, scale=1.0):
    s = scale
    add(e, 8 - 2.6 * s, y - 2.2 * s, 6.2, 8 + 2.6 * s, y + 2.0 * s, 9.8, uv=[0, 0, 16, 16])
    add(e, 8 - 1.4 * s, y - 1.4 * s, 5.0, 8 + 1.4 * s, y + 0.6 * s, 6.2, uv=[0, 0, 16, 8])
    add(e, 8 - 0.5 * s, y - 0.7 * s, 4.5, 8 + 0.5 * s, y + 0.1 * s, 5.0, uv=[8, 8, 16, 16])
    for sx in (-1, 1):
        add(e, 8 + sx * 2.0 * s - 0.7 * s, y + 2.0 * s, 6.6, 8 + sx * 2.0 * s + 0.7 * s, y + 3.6 * s, 9.4,
            uv=[8, 0, 16, 8], rot=("z", -22.5 if sx > 0 else 22.5))
        add(e, 8 + sx * 1.15 * s - 0.45 * s, y + 0.5 * s, 5.0 - 0.15, 8 + sx * 1.15 * s + 0.45 * s, y + 1.05 * s, 5.0,
            uv=[8, 8, 16, 16])
        add(e, 8 + sx * 0.9 * s - 0.35 * s, y - 1.5 * s, 4.6, 8 + sx * 0.9 * s + 0.35 * s, y - 0.3 * s, 5.0,
            uv=[8, 8, 16, 16])
        add(e, 8 + sx * 1.7 * s - 0.4 * s, y + 1.4 * s, 5.6, 8 + sx * 1.7 * s + 0.4 * s, y + 1.8 * s, 6.4,
            uv=[0, 0, 8, 8], rot=("z", -22.5 * sx))
        add(e, 8 + sx * 2.4 * s - 0.35 * s, y - 0.2 * s, 6.2, 8 + sx * 2.4 * s + 0.35 * s, y + 1.2 * s, 7.0,
            uv=[0, 0, 8, 8])
    for i in range(3):
        add(e, 7.0, y + 2.0 * s + i * 0.9 * s, 6.0, 9.0, y + 2.5 * s + i * 0.9 * s, 6.4, uv=[0, 0, 8, 8])
        add(e, 6.6, y + 1.9 * s + i * 0.9 * s, 6.3, 7.2, y + 2.3 * s + i * 0.9 * s, 6.8, uv=[8, 0, 16, 8],
            rot=("z", 22.5))
        add(e, 8.8, y + 1.9 * s + i * 0.9 * s, 6.3, 9.4, y + 2.3 * s + i * 0.9 * s, 6.8, uv=[8, 0, 16, 8],
            rot=("z", -22.5))


def claw_slashes(e, n=3, length=12.0, spacing=2.2, y=8.0, angled=True):
    for i in range(n):
        off = (i - (n - 1) / 2) * spacing
        add(e, 8 - length / 2, y + off - 0.45, 6.4, 8 + length / 2, y + off + 0.45, 7.0,
            uv=[0, 0, 16, 4], rot=("z", 45 if angled else 0))


def spider_legs(e, n=8, r=5.5, y=8.0, len=5.0):
    for i in range(n):
        a = 2 * math.pi * i / n
        x0 = 8 + 1.6 * math.cos(a)
        z0 = 8 + 1.6 * math.sin(a)
        x1 = 8 + (1.6 + len) * math.cos(a)
        z1 = 8 + (1.6 + len) * math.sin(a)
        add(e, x0 - 0.5, y - 0.5, z0 - 0.5, x1 + 0.5, y + 0.5, z1 + 0.5,
            uv=[0, 0, 16, 4], rot=("y", 22.5 if i % 2 else -22.5))
        spire(e, x1, z1, y - 1.2, y - 0.2, 0.8, 2)


def pagoda(e, tiers=5, w=3.4, h=2.2):
    y = 0.4
    for i in range(tiers):
        ww = w * (1.0 - i * 0.11)
        add(e, 8 - ww, y, 8 - ww, 8 + ww, y + h, 8 + ww, uv=[0, 0, 16, 8])
        add(e, 8 - ww - 1.0, y + h, 8 - ww - 1.0, 8 + ww + 1.0, y + h + 0.5, 8 + ww + 1.0, uv=[8, 0, 16, 8])
        y += h + 0.5
    spire(e, 8, 8, y, y + 3.0, 1.0, 3)


def lotus(e, outer=12, r=6.2, inner=8, y=3.0, size=2.8):
    petals(e, outer, r, y, size)
    petals(e, inner, r * 0.62, y + 1.8, size * 0.8, inner=True)
    orb(e, 8, y + 3.4, 8, 1.3, 1)


def shield(e, w=6.0, top=13.0, bot=2.0):
    add(e, 8 - w, top - 4.0, 7.4, 8 + w, top, 8.6, uv=[0, 0, 16, 16])
    add(e, 8 - w * 0.65, top - 8.0, 7.4, 8 + w * 0.65, top - 4.0, 8.6, uv=[0, 0, 16, 16])
    add(e, 8 - w * 0.3, bot, 7.4, 8 + w * 0.3, top - 8.0, 8.6, uv=[0, 0, 16, 16])
    add(e, 8 - 1.4, top - 6.4, 7.0, 8 + 1.4, top - 3.6, 9.0, uv=[8, 8, 16, 16])


def mirror(e, r=5.0, y=8.0):
    add(e, 8 - r, y - r, 7.6, 8 + r, y + r, 8.4, uv=[0, 0, 16, 16])
    for dx, dy, dw, dh in ((-r, r - 1.2, 1.6, 1.2), (r - 1.6, r - 1.2, 1.6, 1.2), (-r, -r, 1.6, 1.2), (r - 1.6, -r, 1.6, 1.2)):
        add(e, 8 + dx, y + dy, 7.2, 8 + dx + dw, y + dy + dh, 8.8, uv=[8, 0, 16, 8])
    add(e, 7.4, 0.5, 7.2, 8.6, y - r + 0.2, 8.8, uv=[0, 0, 4, 16])
    add(e, 6.4, 0.0, 7.0, 9.6, 1.2, 9.0, uv=[0, 0, 8, 8])


def moon(e, r=6.0, cy=8.0, cut=3.0):
    n = 18
    for i in range(n):
        a = 2 * math.pi * i / n
        x = 8 + r * math.cos(a)
        yy = cy + r * math.sin(a)
        if math.cos(a) < -0.25 and abs(math.sin(a)) < 0.72:
            continue
        add(e, x - 1.1, yy - 0.7, 7.2, x + 1.1, yy + 0.7, 8.8, uv=[0, 0, 8, 8])


def crab_body(e, y=7.0, s=1.0):
    add(e, 8 - s, y - 1.0 * s, 6.4, 8 + s, y + 1.0 * s, 9.6, uv=[0, 0, 16, 16])
    add(e, 6.6, y + 1.0 * s, 7.0, 9.4, y + 2.4 * s, 9.0, uv=[8, 0, 16, 8])


def sausage(e, y0=3.0, y1=12.0, w=2.2, tilt=0.0, x=8.0):
    n = 5
    for i in range(n):
        yy = y0 + (y1 - y0) * i / n
        ww = w if 0 < i < n - 1 else w * 0.75
        add(e, x - ww / 2, yy, 8 - ww / 2, x + ww / 2, yy + (y1 - y0) / n + 0.2, 8 + ww / 2,
            uv=[0, 0, 8, 8], rot=("z", tilt))


def rabbit_head(e, y=9.0, s=1.0):
    add(e, 8 - 1.8 * s, y - 1.6 * s, 7.0, 8 + 1.8 * s, y + 1.2 * s, 9.4, uv=[0, 0, 16, 16])
    add(e, 8 - 0.5 * s, y - 0.8 * s, 6.5, 8 + 0.5 * s, y - 0.1 * s, 7.0, uv=[8, 8, 16, 16])
    for sx in (-1, 1):
        add(e, 8 + sx * 0.9 * s - 0.55 * s, y + 1.2 * s, 7.4,
            8 + sx * 0.9 * s + 0.55 * s, y + 5.4 * s, 8.6, uv=[0, 0, 8, 16])
        add(e, 8 + sx * 0.95 * s - 0.45 * s, y + 1.6 * s, 7.25,
            8 + sx * 0.95 * s + 0.45 * s, y + 5.0 * s, 7.4, uv=[8, 0, 16, 16])
        add(e, 8 + sx * 1.0 * s - 0.4 * s, y + 0.1 * s, 6.85,
            8 + sx * 1.0 * s + 0.4 * s, y + 0.7 * s, 7.0, uv=[8, 8, 16, 16])


def armor_torso(e, y=5.0):
    add(e, 5.4, y, 6.4, 10.6, y + 7.0, 9.6, uv=[0, 0, 16, 16])
    add(e, 4.4, y + 5.6, 6.8, 11.6, y + 7.2, 9.2, uv=[8, 0, 16, 8])
    for sx in (-1, 1):
        add(e, 8 + sx * 3.4 - 1.4, y + 6.6, 6.8, 8 + sx * 3.4 + 1.4, y + 9.2, 9.2,
            uv=[0, 0, 8, 8], rot=("z", -22.5 if sx > 0 else 22.5))


# ============================================================ 96 个魂技建模配方
def build_elements(wid, slot):
    e = []
    rnd = random.Random(wid * 100 + slot)
    if wid == 1:  # 昊天锤
        if slot == 5:
            hammer(e, y_top=10.0)
            ring(e, 6.4, 0.8, 0.8, 0.8, 18)
            ring(e, 4.6, 1.8, 0.6, 0.6, 14)
            spikes(e, 10, 6.8, 0.0, 3.2, 0.9)
        elif slot == 6:
            for k in range(9):
                cx = 2.2 + (k % 3) * 5.8
                cy = 2.0 + (k // 3) * 4.6
                add(e, cx - 1.3, cy + 1.2, 7.4, cx + 1.3, cy + 2.6, 8.6, uv=[0, 0, 8, 8])
                add(e, cx - 0.35, cy - 1.8, 7.7, cx + 0.35, cy + 1.4, 8.3, uv=[0, 0, 4, 16])
            vring(e, 6.6, 8.0, 0.5, 18)
        elif slot == 7:
            hammer(e, y_top=9.0, head_w=12.0, head_h=4.0, head_d=5.4, studs=3)
            ring(e, 6.8, 1.4, 0.7, 0.7, 18)
            vring(e, 6.4, 8.0, 0.7, 18)
            spikes(e, 5, 2.6, 13.6, 2.6, 0.7)
        elif slot == 8:
            hammer(e, y_top=9.6, head_w=11.0, rot=("z", 22.5))
            for i in range(10):
                a = 2 * math.pi * i / 10
                rr = 6.2
                x, z = 8 + rr * math.cos(a), 8 + rr * math.sin(a)
                yy = 3 + (i % 3) * 3.6
                add(e, x - 0.7, yy - 0.7, z - 0.7, x + 0.7, yy + 0.7, z + 0.7, uv=[8, 8, 16, 16])
            ring(e, 6.2, 8.0, 0.4, 0.4, 16)
        elif slot == 9:
            for k in range(3):
                hammer(e, y_top=3.0 + k * 3.4, head_w=6.0 - k * 0.8, head_h=2.2, head_d=3.0,
                       handle=5.0 + k * 3.0, studs=1)
            add(e, 7.2, 1.0, 7.2, 8.8, 15.4, 8.8, uv=[0, 0, 4, 16])
            ring(e, 7.0, 12.4, 0.5, 0.5, 18)
        else:
            hammer(e, y_top=8.4, head_w=13.0, head_h=4.4, head_d=5.8, studs=3, handle=13.0)
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            vring(e, 6.8, 8.0, 0.7, 20)
            vring(e, 5.4, 8.0, 0.6, 16, rot=("y", 45))
            spikes(e, 8, 4.6, 14.2, 3.0, 0.8)
            orb(e, 8, 14.2, 8, 1.2, 1)

    elif wid == 2:  # 蓝电霸王龙
        if slot == 5:
            dragon_head(e, 9.0, 1.25)
            for sx in (-1, 1):
                add(e, 8 + sx * 2.0, 12.4, 6.0, 8 + sx * 3.2, 13.2, 6.8, uv=[0, 0, 8, 8], rot=("z", 22.5 * sx))
                wings(e, 4.4, 3, 9.0, sx, 22.5)
            for k in range(4):
                add(e, 7.4 + k * 0.5, 4 + k * 1.6, 5.0, 8.6 - k * 0.5, 5.2 + k * 1.6, 5.8, uv=[8, 0, 16, 8])
            spiral(e, 1.6, 6.2, 1.6, 1.6, 12.4, 22)
            vring(e, 6.2, 8.0, 0.5, 18)
            ring(e, 6.2, 1.0, 0.5, 0.5, 16)
        elif slot == 6:
            dragon_head(e, 10.0, 1.0)
            for k in range(6):
                t = k / 5
                w = 3.4 - t * 2.6
                add(e, 8 - w / 2, 7.8 - t * 0.6, 3.2 - t * 2.0, 8 + w / 2, 8.6 - t * 0.6, 5.2 - t * 1.4, uv=[0, 0, 16, 8])
                add(e, 8 - w * 0.6, 8.6 - t * 0.6, 4.4 - t * 1.8, 8 + w * 0.6, 9.2 - t * 0.6, 5.4 - t * 1.4, uv=[8, 0, 16, 8])
            vring(e, 5.6, 8.0, 0.5, 16)
            ring(e, 6.0, 1.0, 0.6, 0.6, 18)
        elif slot == 7:
            wings(e, 7.0, 5, 9.0, 1)
            wings(e, 7.0, 5, 9.0, -1)
            orb(e, 8, 8.4, 8, 1.6, 2)
            spiral(e, 1.4, 6.4, 2.0, 2.0, 13.0, 26)
        elif slot == 8:
            for k in range(3):
                x = 3.2 + k * 4.8
                add(e, x - 0.5, 3.0, 7.4, x + 0.5, 14.0, 8.6, uv=[0, 0, 8, 16])
                spire(e, x, 8, 14.0, 16.6, 1.1, 2)
            ring(e, 7.0, 13.2, 1.1, 1.1, 18)
            ring(e, 5.0, 12.2, 0.8, 0.8, 14)
            dragon_head(e, 3.4, 0.7)
        elif slot == 9:
            serpents(e, 4.4, 2.0, 12.4, 20, True)
            vring(e, 6.6, 8.0, 0.7, 18)
            ring(e, 6.0, 1.2, 0.6, 0.6, 16)
            spikes(e, 6, 5.2, 13.8, 2.4, 0.7)
        else:
            dragon_head(e, 10.4, 1.4)
            for i in range(9):
                a = 2 * math.pi * i / 9
                x, z = 8 + 6.4 * math.cos(a), 8 + 6.4 * math.sin(a)
                spire(e, x, z, 1.0, 8.0 + (i % 2) * 2.4, 1.0, 4)
            ring(e, 6.4, 1.0, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            vring(e, 5.0, 8.0, 0.5, 16, rot=("y", 45))

    elif wid == 3:  # 邪火凤凰
        if slot == 5:
            for i in range(10):
                a = 2 * math.pi * i / 10
                x, z = 8 + 5.2 * math.cos(a), 8 + 5.2 * math.sin(a)
                yy = 3.0 + (i % 4) * 2.8
                add(e, x - 0.8, yy - 0.8, z - 0.8, x + 0.8, yy + 0.8, z + 0.8, uv=[0, 0, 8, 8])
                add(e, x - 0.3, yy + 0.8, z - 0.3, x + 0.3, yy + 3.4, z + 0.3, uv=[8, 0, 16, 8])
            ring(e, 5.2, 1.0, 0.6, 0.6, 16)
        elif slot == 6:
            add(e, 7.0, 7.0, 4.0, 9.0, 9.0, 13.0, uv=[0, 0, 16, 16])
            for sx in (-1, 1):
                add(e, 8 + sx * 1.0, 8.2, 8.0, 8 + sx * 6.6, 9.4, 9.0, uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
                add(e, 8 + sx * 1.0, 6.8, 10.0, 8 + sx * 4.6, 7.6, 10.8, uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
                wings(e, 4.8, 3, 9.4, sx, 22.5)
            for k in range(4):
                add(e, 7.2, 6.0 - k * 0.8, 13.2 + k * 1.6, 8.8, 7.2 - k * 0.8, 14.4 + k * 1.6, uv=[8, 0, 16, 8])
            spiral(e, 1.6, 5.6, 1.5, 2.0, 12.0, 20)
            vring(e, 6.0, 8.4, 0.5, 18)
            ring(e, 5.6, 1.0, 0.5, 0.5, 16)
        elif slot == 7:
            wings(e, 7.0, 6, 9.2, 1)
            wings(e, 7.0, 6, 9.2, -1)
            orb(e, 8, 8.6, 8, 1.6, 2)
            for k in range(4):
                add(e, 7.3, 3.0 + k * 1.2, 4.6, 8.7, 3.8 + k * 1.2, 6.4, uv=[0, 0, 8, 8])
            ring(e, 6.4, 1.2, 0.6, 0.6, 18)
        elif slot == 8:
            wings(e, 6.0, 4, 9.0, 1)
            wings(e, 6.0, 4, 9.0, -1)
            orb(e, 8, 8.0, 8, 1.8, 2)
            for i in range(10):
                a = math.pi * (0.15 + 0.7 * i / 9) - math.pi / 2
                x, y = 8 + 5.0 * math.cos(a), 8 + 5.0 * math.sin(a) + 2.0
                add(e, x - 0.9, y - 0.7, 7.0, x + 0.9, y + 0.7, 9.0, uv=[8, 0, 16, 8])
                spire(e, x, 8, y + 0.7, y + 2.4, 0.7, 2)
        elif slot == 9:
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            ring(e, 4.8, 12.6, 0.6, 0.6, 16)
            spiral(e, 1.8, 6.8, 2.2, 1.4, 12.0, 30)
            wings(e, 5.0, 4, 9.0, 1)
            wings(e, 5.0, 4, 9.0, -1)
            orb(e, 8, 8.0, 8, 1.5, 2)
            spikes(e, 8, 6.6, 1.4, 4.2, 0.9)
        else:
            wings(e, 7.6, 7, 9.4, 1)
            wings(e, 7.6, 7, 9.4, -1)
            orb(e, 8, 8.6, 8, 2.0, 2)
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            spikes(e, 12, 5.2, 14.2, 3.0, 0.9)
            for i in range(8):
                a = 2 * math.pi * i / 8
                add(e, 8 + 5.2 * math.cos(a) - 0.5, 15.4, 8 + 5.2 * math.sin(a) - 0.5,
                    8 + 5.2 * math.cos(a) + 0.5, 16.8, 8 + 5.2 * math.sin(a) + 0.5, uv=[8, 8, 16, 16])

    elif wid == 4:  # 白虎
        if slot == 5:
            tiger_head(e, 8.6, 1.35)
            ring(e, 6.2, 1.0, 0.7, 0.7, 18)
            spikes(e, 10, 5.0, 11.6, 3.0, 0.8)
        elif slot == 6:
            claw_slashes(e, 3, 12.5, 2.4, 8.0)
            tiger_head(e, 8.4, 0.9)
            vring(e, 5.8, 8.0, 0.5, 16)
            ring(e, 5.2, 1.0, 0.5, 0.5, 14)
        elif slot == 7:
            tiger_head(e, 9.0, 1.6)
            vring(e, 6.8, 8.0, 0.7, 20)
            ring(e, 6.4, 1.0, 0.8, 0.8, 18)
            for sx in (-1, 1):
                spire(e, 8 + sx * 5.2, 8, 7.0, 13.0, 1.3, 4)
        elif slot == 8:
            tiger_head(e, 8.0, 1.2)
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            for i in range(4):
                a = math.pi / 4 + i * math.pi / 2
                x, z = 8 + 6.0 * math.cos(a), 8 + 6.0 * math.sin(a)
                spire(e, x, z, 1.0, 11.0, 1.3, 4)
            orb(e, 8, 13.6, 8, 1.2, 1)
        elif slot == 9:
            tiger_head(e, 9.4, 1.4)
            for k in range(3):
                vring(e, 4.4 + k * 1.3, 8.0, 0.6, 16)
            ring(e, 6.6, 1.0, 0.7, 0.7, 18)
            spikes(e, 8, 5.4, 12.0, 2.6, 0.8)
        else:
            tiger_head(e, 9.2, 1.7)
            vring(e, 6.6, 8.0, 0.7, 20)
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            ring(e, 4.8, 13.2, 0.6, 0.6, 16)
            spikes(e, 10, 5.4, 13.8, 3.4, 0.9)
            orb(e, 8, 14.6, 8, 1.4, 1)

    elif wid == 5:  # 七杀剑
        if slot == 5:
            for ang in (0, 90, 180, 270):
                add(e, 7.4, 7.4, 7.4, 8.6, 8.6, 1.0, uv=[0, 0, 4, 16], rot=("z", 0) if ang in (0, 180) else None)
            sword(e, 1.0, 14.0, 1.2, 2.2, 8.0)
            sword(e, 1.0, 14.0, 1.2, 2.2, 8.0, rot=("y", 45))
            sword(e, 1.0, 14.0, 1.2, 2.2, 8.0, rot=("y", -45))
            sword(e, 1.0, 13.0, 1.0, 1.8, 8.0, rot=("z", 22.5))
            sword(e, 1.0, 13.0, 1.0, 1.8, 8.0, rot=("z", -22.5))
            vring(e, 6.0, 8.0, 0.6, 18)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
            orb(e, 8, 8.0, 8, 1.3, 1)
        elif slot == 6:
            sword(e, 0.6, 15.0, 1.5, 2.6, 8.0)
            for i in range(10):
                a = 2 * math.pi * i / 10
                x, z = 8 + 5.6 * math.cos(a), 8 + 5.6 * math.sin(a)
                yy = 2.0 + (i % 3) * 1.8
                add(e, x - 0.55, yy, z - 0.55, x + 0.55, yy + 5.4, z + 0.55, uv=[0, 0, 4, 16])
                add(e, x - 1.4, yy + 3.2, z - 0.55, x + 1.4, yy + 3.8, z + 0.55, uv=[0, 0, 8, 4])
            ring(e, 5.6, 1.0, 0.6, 0.6, 18)
        elif slot == 7:
            sword(e, 0.4, 15.0, 1.8, 3.0, 8.0)
            for sx in (-1, 1):
                for k in range(4):
                    add(e, 8 + sx * 1.2, 4.0 + k * 1.6, 7.6, 8 + sx * (4.6 + k * 0.9), 4.7 + k * 1.6, 8.4,
                        uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
            vring(e, 6.6, 8.0, 0.6, 18)
            ring(e, 5.4, 1.0, 0.6, 0.6, 16)
        elif slot == 8:
            for ang in (22.5, -22.5):
                add(e, 2.0, 1.2, 7.4, 14.0, 13.2, 8.6, uv=[0, 0, 16, 16], rot=("z", ang))
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            spikes(e, 8, 6.2, 1.0, 5.0, 1.0)
            orb(e, 8, 9.0, 8, 1.5, 1)
        elif slot == 9:
            sword(e, 0.4, 15.2, 1.8, 3.0, 8.0, rot=("z", 22.5))
            sword(e, 0.4, 15.2, 1.8, 3.0, 8.0, rot=("z", -22.5))
            vring(e, 6.6, 8.0, 0.7, 20)
            orb(e, 8, 8.0, 8, 1.5, 2)
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
        else:
            sword(e, 0.2, 15.4, 2.0, 3.4, 8.0)
            for i in range(14):
                a = 2 * math.pi * i / 14
                x, z = 8 + 6.6 * math.cos(a), 8 + 6.6 * math.sin(a)
                yy = 1.6 + (i % 4) * 1.4
                add(e, x - 0.45, yy, z - 0.45, x + 0.45, yy + 4.4, z + 0.45, uv=[0, 0, 4, 16])
            ring(e, 6.6, 0.9, 0.8, 0.8, 20)
            vring(e, 6.8, 8.0, 0.7, 20)
            vring(e, 5.2, 8.0, 0.5, 16, rot=("y", 45))
            orb(e, 8, 8.0, 8, 1.8, 2)

    elif wid == 6:  # 六翼天使
        if slot == 5:
            sword(e, 0.6, 15.0, 1.8, 3.2, 8.0)
            for sx in (-1, 1):
                for k in range(3):
                    add(e, 8 + sx * 1.0, 5.0 + k * 1.8, 7.6, 8 + sx * (5.0 - k * 0.8), 5.6 + k * 1.8, 8.4,
                        uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
            vring(e, 6.4, 8.0, 0.6, 18)
            ring(e, 5.2, 1.0, 0.5, 0.5, 16)
        elif slot == 6:
            for k in range(5):
                t = k / 4
                w = 1.6 + t * 4.2
                add(e, 8 - w / 2, 7.4 - t * 0.4, 10.0 - t * 6.4, 8 + w / 2, 8.6 + t * 0.4, 12.0 - t * 6.4,
                    uv=[0, 0, 16, 8])
            for k in range(3):
                vring(e, 4.2 + k * 1.5, 8.0, 0.6, 16)
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
        elif slot == 7:
            for k in range(3):
                yy = 5.4 + k * 3.4
                wings(e, 5.2 - k * 0.4, 4, yy, 1, 22.5)
                wings(e, 5.2 - k * 0.4, 4, yy, -1, 22.5)
            vring(e, 5.8, 11.6, 0.7, 18)
            add(e, 7.2, 1.0, 7.2, 8.8, 13.0, 8.8, uv=[0, 0, 4, 16])
            orb(e, 8, 13.8, 8, 1.6, 1)
        elif slot == 8:
            vring(e, 6.8, 10.0, 0.8, 20)
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            orb(e, 8, 8.4, 8, 1.8, 2)
            for i in range(6):
                a = 2 * math.pi * i / 6
                x, z = 8 + 5.8 * math.cos(a), 8 + 5.8 * math.sin(a)
                spire(e, x, z, 1.0, 10.0, 1.2, 4)
            for sx in (-1, 1):
                wings(e, 5.0, 4, 6.6, sx)
        elif slot == 9:
            for k in range(3):
                yy = 5.0 + k * 3.2
                wings(e, 5.8 - k * 0.5, 5, yy, 1)
                wings(e, 5.8 - k * 0.5, 5, yy, -1)
            sword(e, 0.2, 15.0, 1.8, 3.2, 8.0)
            vring(e, 6.4, 8.0, 0.7, 20)
            ring(e, 6.6, 1.0, 0.7, 0.7, 18)
            spikes(e, 5, 2.4, 14.6, 2.4, 0.7)
        else:
            for k in range(3):
                yy = 4.0 + k * 3.4
                wings(e, 7.0 - k * 0.5, 6, yy, 1)
                wings(e, 7.0 - k * 0.5, 6, yy, -1)
            armor_torso(e, 4.4)
            for sx in (-1, 1):
                sword(e, 0.4, 13.0, 1.4, 2.6, 8.0, rot=("z", -22.5 * sx))
            vring(e, 6.8, 9.0, 0.8, 20)
            ring(e, 7.0, 1.0, 0.8, 0.8, 20)
            spikes(e, 6, 2.4, 12.6, 2.4, 0.7)

    elif wid == 7:  # 蓝银皇
        if slot == 5:
            ring(e, 6.6, 0.9, 0.8, 0.8, 20)
            for i in range(9):
                a = 2 * math.pi * i / 9
                x, z = 8 + 5.6 * math.cos(a), 8 + 5.6 * math.sin(a)
                spire(e, x, z, 0.8, 7.0 + (i % 3) * 2.6, 1.2, 4)
            add(e, 7.4, 1.0, 7.4, 8.6, 14.5, 8.6, uv=[0, 0, 4, 16])
        elif slot == 6:
            mirror(e, 5.2, 8.4)
            ring(e, 6.4, 1.0, 0.7, 0.7, 18)
            vring(e, 6.2, 8.4, 0.5, 18)
            for i in range(6):
                a = 2 * math.pi * i / 6
                x, z = 8 + 6.2 * math.cos(a), 8 + 6.2 * math.sin(a)
                add(e, x - 0.5, 2.0 + i * 1.2, z - 0.5, x + 0.5, 4.0 + i * 1.2, z + 0.5, uv=[8, 8, 16, 16])
            for i in range(6):
                a = 2 * math.pi * (i + 0.5) / 6
                x, z = 8 + 4.4 * math.cos(a), 8 + 4.4 * math.sin(a)
                add(e, x - 0.7, 5.0 + i * 1.2, z - 0.7, x + 0.7, 6.2 + i * 1.2, z + 0.7, uv=[0, 0, 8, 8])
        elif slot == 7:
            spiral(e, 1.2, 6.6, 2.4, 1.6, 12.4, 32)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            orb(e, 8, 8.0, 8, 2.0, 2)
            for sx in (-1, 1):
                for k in range(4):
                    add(e, 8 + sx * 2.4, 6.0 + k * 1.0, 7.2, 8 + sx * (5.6 - k * 0.6), 6.5 + k * 1.0, 8.0,
                        uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
        elif slot == 8:
            serpents(e, 4.6, 1.8, 12.6, 20, True)
            ring(e, 6.6, 0.9, 0.7, 0.7, 18)
            vring(e, 6.2, 8.0, 0.6, 18)
        elif slot == 9:
            for k in range(3):
                ring(e, 5.4 - k * 0.7, 3.0 + k * 3.2, 1.0, 1.0, 18)
            dragon_head(e, 13.0, 0.9)
            spire(e, 8, 8, 0.8, 10.0, 1.6, 4)
            ring(e, 6.8, 0.9, 0.7, 0.7, 20)
        else:
            lotus(e, 12, 6.6, 8, 2.4, 3.0)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            spiral(e, 2.0, 6.8, 1.8, 1.6, 13.0, 28)
            orb(e, 8, 8.0, 8, 1.6, 2)

    elif wid == 8:  # 碧磷蛇皇
        if slot == 5:
            shield(e, 6.0, 13.4, 2.2)
            for k in range(3):
                ring(e, 5.8 - k * 0.9, 2.4 + k * 3.2, 0.9, 0.9, 16)
            spiral(e, 1.8, 5.8, 2.0, 1.6, 11.6, 24)
            orb(e, 8, 8.4, 8, 1.4, 1)
        elif slot == 6:
            for i in range(8):
                a = 2 * math.pi * i / 8
                x, z = 8 + 5.6 * math.cos(a), 8 + 5.6 * math.sin(a)
                spire(e, x, z, 0.8, 8.0 + (i % 2) * 2.4, 1.0, 4)
            ring(e, 5.6, 1.0, 0.7, 0.7, 18)
            spiral(e, 1.4, 5.0, 2.0, 2.0, 9.0, 24)
            ring(e, 3.4, 10.0, 0.6, 0.6, 12)
        elif slot == 7:
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            for k in range(3):
                ring(e, 5.4 - k * 0.8, 2.6 + k * 1.8, 0.7, 0.7, 16)
            dragon_head(e, 11.0, 1.0)
            for sx in (-1, 1):
                add(e, 8 + sx * 1.0 - 0.4, 3.0, 5.0, 8 + sx * 1.0 + 0.4, 7.0, 5.8, uv=[8, 0, 16, 8])
            for i in range(6):
                a = 2 * math.pi * i / 6
                add(e, 8 + 6.2 * math.cos(a) - 0.6, 4.0 + i * 1.2, 8 + 6.2 * math.sin(a) - 0.6,
                    8 + 6.2 * math.cos(a) + 0.6, 5.3 + i * 1.2, 8 + 6.2 * math.sin(a) + 0.6, uv=[0, 0, 8, 8])
        elif slot == 8:
            vring(e, 6.6, 8.0, 0.8, 20)
            ring(e, 6.6, 1.0, 0.8, 0.8, 20)
            for i in range(12):
                a = 2 * math.pi * i / 12
                add(e, 8 + 1.6 * math.cos(a) - 0.35, 8 + 1.6 * math.sin(a) - 0.35, 7.2,
                    8 + 5.6 * math.cos(a) + 0.35, 8 + 5.6 * math.sin(a) + 0.35, 8.8, uv=[8, 0, 16, 8])
            for k in range(2):
                spire(e, 8, 8, 6.0 - k * 5.4, 8.0 - k * 5.4, 1.4 - k * 0.4, 2)
                spire(e, 8, 8, 8.0 + k * 5.4, 10.0 + k * 5.4, 1.4 - k * 0.4, 2)
        elif slot == 9:
            add(e, 7.2, 1.0, 7.2, 8.8, 14.6, 8.8, uv=[0, 0, 4, 16])
            for k in range(4):
                ring(e, 4.2 - k * 0.5, 2.4 + k * 3.0, 0.8, 0.8, 14)
            vring(e, 6.4, 8.0, 0.6, 18)
            serpents(e, 3.4, 1.6, 12.0, 14, False)
            orb(e, 8, 14.8, 8, 1.3, 1)
        else:
            serpents(e, 4.8, 1.8, 12.8, 22, True)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            ring(e, 5.0, 13.2, 0.6, 0.6, 16)
            spikes(e, 10, 6.2, 1.2, 3.4, 0.9)
            orb(e, 8, 14.6, 8, 1.4, 1)
            for i in range(6):
                a = 2 * math.pi * i / 6
                add(e, 8 + 6.0 * math.cos(a) - 0.6, 4.0 + i * 1.4, 8 + 6.0 * math.sin(a) - 0.6,
                    8 + 6.0 * math.cos(a) + 0.6, 5.3 + i * 1.4, 8 + 6.0 * math.sin(a) + 0.6, uv=[0, 0, 8, 8])

    elif wid == 9:  # 幽冥灵猫
        if slot == 5:
            for k in range(3):
                x = 4.4 + k * 3.6
                yy = 6.2 + k * 1.0
                add(e, x - 1.4, yy, 7.0, x + 1.4, yy + 2.8, 9.0, uv=[0, 0, 16, 16])
                add(e, x - 1.0, yy + 2.8, 7.4, x - 0.2, yy + 5.0, 8.6, uv=[0, 0, 8, 16])
                add(e, x + 0.2, yy + 2.8, 7.4, x + 1.0, yy + 5.0, 8.6, uv=[0, 0, 8, 16])
                add(e, x - 0.4, yy - 2.4, 7.6, x + 0.4, yy, 8.4, uv=[0, 0, 4, 16])
            for k in range(4):
                add(e, 2.0, 3.0 + k * 3.0, 7.4, 7.2, 3.5 + k * 3.0, 8.6, uv=[0, 0, 16, 4])
            spiral(e, 1.6, 6.0, 2.0, 1.6, 12.6, 26)
            ring(e, 6.0, 1.0, 0.6, 0.6, 18)
            vring(e, 6.0, 8.0, 0.5, 16)
        elif slot == 6:
            for k in range(3):
                orb(e, 4.0 + k * 4.0, 7.0 + k * 1.6, 8.0, 1.3, 1)
                add(e, 4.0 + k * 4.0 - 0.5, 8.2 + k * 1.6, 7.5, 4.0 + k * 4.0 + 0.5, 8.8 + k * 1.6, 8.5, uv=[8, 0, 16, 8])
            claw_slashes(e, 3, 10.0, 2.0, 7.0)
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
        elif slot == 7:
            add(e, 6.2, 6.4, 6.6, 9.8, 10.2, 9.4, uv=[0, 0, 16, 16])
            for sx in (-1, 1):
                add(e, 8 + sx * 1.4 - 0.6, 10.2, 7.2, 8 + sx * 1.4 + 0.6, 14.4, 8.8, uv=[0, 0, 8, 16])
                add(e, 8 + sx * 2.6 - 0.5, 4.6, 7.4, 8 + sx * 2.6 + 0.5, 6.6, 8.6, uv=[0, 0, 8, 8])
            for k in range(3):
                vring(e, 5.0 + k * 1.0, 8.0, 0.5, 16)
            ring(e, 6.6, 0.9, 0.7, 0.7, 18)
        elif slot == 8:
            spiral(e, 1.4, 6.6, 2.4, 1.6, 13.2, 30)
            claw_slashes(e, 4, 12.0, 1.9, 8.0)
            orb(e, 8, 8.0, 8, 1.4, 1)
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
        elif slot == 9:
            for k in range(9):
                add(e, 2.2, 2.2 + k * 1.35, 7.2, 13.8, 2.7 + k * 1.35, 8.0, uv=[0, 0, 16, 4],
                    rot=("z", 45 if k % 2 else 22.5))
            add(e, 6.4, 5.0, 6.4, 9.6, 10.0, 9.6, uv=[0, 0, 16, 16])
            for sx in (-1, 1):
                add(e, 8 + sx * 1.2 - 0.5, 10.0, 7.4, 8 + sx * 1.2 + 0.5, 14.0, 8.6, uv=[0, 0, 8, 16])
            vring(e, 6.4, 8.0, 0.6, 18)
            ring(e, 5.8, 0.9, 0.6, 0.6, 16)
        else:
            add(e, 6.0, 6.2, 6.2, 10.0, 10.6, 9.8, uv=[0, 0, 16, 16])
            for sx in (-1, 1):
                add(e, 8 + sx * 1.6 - 0.65, 10.6, 7.0, 8 + sx * 1.6 + 0.65, 15.4, 9.0, uv=[0, 0, 8, 16])
                wings(e, 6.6, 5, 8.6, sx, 45)
                add(e, 8 + sx * 3.4 - 0.7, 5.4, 7.4, 8 + sx * 3.4 + 0.7, 7.0, 8.6, uv=[8, 8, 16, 16])
            vring(e, 6.8, 8.0, 0.7, 20)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            spikes(e, 6, 3.0, 13.4, 2.6, 0.7)

    elif wid == 10:  # 奇茸通天菊
        if slot == 5:
            lotus(e, 12, 6.0, 8, 2.4, 2.8)
            ring(e, 6.6, 0.9, 0.7, 0.7, 20)
            spikes(e, 8, 6.2, 0.8, 3.4, 0.7)
        elif slot == 6:
            petals(e, 16, 6.6, 3.0, 3.0)
            petals(e, 8, 4.0, 4.8, 2.4, True)
            vring(e, 6.4, 8.0, 0.6, 18)
            for i in range(6):
                a = 2 * math.pi * i / 6
                add(e, 8 + 4.8 * math.cos(a) - 0.4, 2.0 + i * 1.8, 8 + 4.8 * math.sin(a) - 0.4,
                    8 + 4.8 * math.cos(a) + 0.4, 3.4 + i * 1.8, 8 + 4.8 * math.sin(a) + 0.4, uv=[8, 8, 16, 16])
            orb(e, 8, 6.2, 8, 1.5, 1)
        elif slot == 7:
            lotus(e, 12, 5.6, 8, 1.8, 2.6)
            add(e, 7.0, 1.0, 7.0, 9.0, 15.0, 9.0, uv=[0, 0, 4, 16])
            for k in range(4):
                vring(e, 4.0 + k * 1.0, 8.0, 0.5, 16)
            ring(e, 6.6, 0.9, 0.7, 0.7, 18)
        elif slot == 8:
            for i in range(12):
                a = 2 * math.pi * i / 12
                x, z = 8 + 5.4 * math.cos(a), 8 + 5.4 * math.sin(a)
                yy = 2.0 + (i % 5) * 2.2
                add(e, x - 0.9, yy, z - 0.9, x + 0.9, yy + 0.5, z + 0.9, uv=[0, 0, 8, 8],
                    rot=("y", 22.5 if i % 2 else -22.5))
            ring(e, 5.4, 1.0, 0.6, 0.6, 16)
            for k in range(3):
                spire(e, 8, 8, 5.0 + k * 3.0, 6.6 + k * 3.0, 1.2, 2)
        elif slot == 9:
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            petals(e, 8, 6.0, 2.4, 2.6)
            vring(e, 6.4, 8.0, 0.6, 18)
            orb(e, 8, 8.0, 8, 1.6, 2)
            for k in range(2):
                spire(e, 8, 8, 5.0 - k * 4.4, 7.4 - k * 4.4, 1.4 - k * 0.3, 2)
                spire(e, 8, 8, 8.4 + k * 4.4, 10.8 + k * 4.4, 1.4 - k * 0.3, 2)
        else:
            lotus(e, 16, 6.8, 8, 2.4, 3.0)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            spikes(e, 8, 5.0, 13.6, 2.8, 0.8)
            orb(e, 8, 14.2, 8, 1.4, 1)

    elif wid == 11:  # 死亡蛛皇
        if slot == 5:
            ring(e, 6.4, 1.0, 0.7, 0.7, 18)
            for i in range(8):
                a = 2 * math.pi * i / 8
                x, z = 8 + 5.0 * math.cos(a), 8 + 5.0 * math.sin(a)
                add(e, x - 0.9, 2.0 + i * 1.2, z - 0.9, x + 0.9, 3.4 + i * 1.2, z + 0.9, uv=[0, 0, 8, 8])
            orb(e, 8, 9.0, 8, 1.6, 2)
            spider_legs(e, 6, 4.4, 4.0, 3.6)
        elif slot == 6:
            spider_legs(e, 8, 5.6, 8.0, 5.0)
            add(e, 6.6, 6.4, 6.4, 9.4, 9.6, 9.6, uv=[0, 0, 16, 16])
            for sx in (-1, 1):
                add(e, 8 + sx * 0.9 - 0.4, 5.0, 5.0, 8 + sx * 0.9 + 0.4, 7.2, 5.8, uv=[8, 0, 16, 8])
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 7:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    add(e, 8 + sx * 0.8, 8 + sy * 2.2, 5.6, 8 + sx * 2.2, 8 + sy * 4.6, 6.6,
                        uv=[0, 0, 16, 4], rot=("z", 22.5 * sx))
            orb(e, 8, 8.0, 8, 1.8, 2)
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
            vring(e, 5.8, 8.0, 0.5, 16)
        elif slot == 8:
            for k in range(3):
                yy = 4.4 + k * 4.4
                add(e, 6.4, yy, 6.4, 9.6, yy + 2.4, 9.6, uv=[0, 0, 16, 16])
                spider_legs(e, 6, 4.2, yy + 1.2, 3.4)
            ring(e, 6.6, 0.9, 0.7, 0.7, 18)
        elif slot == 9:
            orb(e, 8, 9.0, 8, 2.0, 2)
            for k in range(3):
                ring(e, 4.4 + k * 1.2, 9.0, 0.6, 0.6, 16)
            spider_legs(e, 8, 5.2, 9.0, 4.4)
            ring(e, 6.6, 0.9, 0.7, 0.7, 20)
            spikes(e, 6, 5.4, 1.0, 3.0, 0.8)
        else:
            spider_legs(e, 8, 5.8, 8.0, 5.4)
            for k in range(5):
                add(e, 8.0, 3.0 + k * 1.8, 6.2, 14.4 - k * 0.8, 4.0 + k * 1.8, 7.0, uv=[0, 0, 16, 4])
            orb(e, 8, 8.0, 8, 1.8, 2)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            spikes(e, 5, 2.6, 13.8, 2.4, 0.7)

    elif wid == 12:  # 鬼魅
        if slot == 5:
            add(e, 5.6, 7.0, 6.8, 10.4, 11.0, 9.2, uv=[0, 0, 16, 16])
            for k in range(4):
                add(e, 6.0 + k * 1.25, 11.0, 7.0, 6.8 + k * 1.25, 14.6 - abs(k - 1.5) * 0.6, 9.0, uv=[0, 0, 8, 16])
            add(e, 4.2, 7.6, 7.0, 5.6, 9.6, 9.0, uv=[0, 0, 8, 8])
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
            vring(e, 6.0, 8.0, 0.5, 16)
        elif slot == 6:
            for sx in (-1, 1):
                add(e, 8 + sx * 3.4 - 1.0, 1.0, 7.0, 8 + sx * 3.4 + 1.0, 14.0, 9.0, uv=[0, 0, 16, 16])
                add(e, 8 + sx * 3.4 - 1.4, 14.0, 6.6, 8 + sx * 3.4 + 1.4, 15.2, 9.4, uv=[8, 0, 16, 8])
            add(e, 3.8, 12.4, 6.8, 12.2, 14.6, 9.2, uv=[0, 0, 16, 8])
            spire(e, 8, 8, 1.0, 8.0, 1.5, 4)
            for k in range(4):
                orb(e, 4.4 + (k % 2) * 7.2, 4.6 + (k // 2) * 4.4, 8.0, 0.9, 0)
            chain(e, 1.4, 6.4, 4)
            ring(e, 6.0, 1.0, 0.6, 0.6, 18)
            vring(e, 6.0, 8.0, 0.5, 16)
        elif slot == 7:
            ring(e, 6.6, 0.9, 0.8, 0.8, 20)
            ring(e, 5.0, 1.8, 0.6, 0.6, 16)
            add(e, 5.8, 4.0, 7.2, 10.2, 8.4, 8.8, uv=[0, 0, 16, 16])
            for k in range(4):
                add(e, 6.2 + k * 1.25, 8.4, 7.4, 6.9 + k * 1.25, 12.0 - abs(k - 1.5) * 0.6, 8.6, uv=[0, 0, 8, 16])
            spiral(e, 2.0, 6.0, 2.0, 1.2, 6.0, 24)
        elif slot == 8:
            for k in range(4):
                x = 4.0 + (k % 2) * 8.0
                yy = 4.4 + (k // 2) * 5.0
                orb(e, x, yy, 8.0, 1.2, 1)
                add(e, x - 0.4, yy - 4.0, 7.6, x + 0.4, yy - 1.2, 8.4, uv=[0, 0, 4, 16])
            ring(e, 6.2, 1.0, 0.6, 0.6, 18)
        elif slot == 9:
            for sx in (-1, 1):
                add(e, 8 + sx * 3.4 - 1.0, 1.0, 7.0, 8 + sx * 3.4 + 1.0, 14.0, 9.0, uv=[0, 0, 16, 16])
            add(e, 4.0, 12.6, 7.0, 12.0, 14.8, 9.0, uv=[0, 0, 16, 8])
            for k in range(4):
                orb(e, 4.4 + (k % 2) * 7.2, 5.0 + (k // 2) * 4.4, 8.0, 1.0, 1)
            chain(e, 1.4, 7.0, 5)
            vring(e, 6.2, 8.0, 0.6, 18)
        else:
            armor_torso(e, 3.6)
            add(e, 4.0, 2.0, 6.6, 12.0, 4.4, 9.4, uv=[0, 0, 16, 8])
            for sx in (-1, 1):
                spire(e, 8 + sx * 4.4, 8, 9.6, 13.4, 1.4, 3)
                spire(e, 8 + sx * 3.4, 8, 10.6, 13.6, 1.0, 2)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            for i in range(8):
                a = 2 * math.pi * i / 8
                orb(e, 8 + 6.0 * math.cos(a), 5.0 + (i % 3) * 3.0, 8 + 6.0 * math.sin(a), 0.9, 0)
            vring(e, 6.4, 8.0, 0.6, 18)

    elif wid == 13:  # 七宝琉璃塔
        if slot == 5:
            pagoda(e, 5, 3.2, 2.0)
            sword(e, 9.0, 15.0, 1.0, 1.8, 8.0)
            ring(e, 6.0, 1.0, 0.6, 0.6, 18)
        elif slot == 6:
            pagoda(e, 6, 2.9, 1.7)
            for i in range(6):
                a = 2 * math.pi * i / 6
                orb(e, 8 + 5.8 * math.cos(a), 4.0 + i * 1.6, 8 + 5.8 * math.sin(a), 0.9, 1)
            ring(e, 5.8, 1.0, 0.6, 0.6, 18)
        elif slot == 7:
            pagoda(e, 9, 2.8, 1.35)
            vring(e, 6.6, 8.0, 0.7, 20)
            ring(e, 6.4, 0.9, 0.7, 0.7, 20)
            for i in range(5):
                spire(e, 8, 8, 14.0 + i * 0.001, 14.0, 0.01, 1)
            spikes(e, 5, 2.6, 13.8, 2.6, 0.6)
        elif slot == 8:
            pagoda(e, 7, 2.9, 1.6)
            shield(e, 6.4, 14.4, 1.4)
            ring(e, 6.6, 0.9, 0.7, 0.7, 20)
            vring(e, 6.4, 8.0, 0.6, 18)
        elif slot == 9:
            pagoda(e, 8, 2.8, 1.5)
            for k in range(3):
                vring(e, 4.6 + k * 1.3, 8.0, 0.6, 18)
            for i in range(6):
                a = 2 * math.pi * i / 6
                spire(e, 8 + 5.6 * math.cos(a), 8 + 5.6 * math.sin(a), 1.0, 7.0, 1.0, 3)
            ring(e, 6.6, 0.9, 0.7, 0.7, 20)
            orb(e, 8, 14.8, 8, 1.2, 1)
        else:
            pagoda(e, 9, 3.0, 1.45)
            for i in range(7):
                a = 2 * math.pi * i / 7
                orb(e, 8 + 6.4 * math.cos(a), 4.0 + (i % 3) * 3.4, 8 + 6.4 * math.sin(a), 1.0, 1)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            vring(e, 5.0, 8.0, 0.5, 16, rot=("y", 45))
            spikes(e, 7, 2.6, 14.2, 2.6, 0.6)

    elif wid == 14:  # 九心海棠
        if slot == 5:
            shield(e, 5.8, 13.2, 2.0)
            lotus(e, 8, 5.4, 4, 1.6, 2.2)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 6:
            mirror(e, 4.8, 8.6)
            lotus(e, 10, 5.8, 4, 1.8, 2.4)
            vring(e, 6.0, 8.0, 0.5, 18)
            ring(e, 5.6, 1.0, 0.5, 0.5, 16)
        elif slot == 7:
            for i in range(14):
                a = 2 * math.pi * i / 14
                x, z = 8 + 5.8 * math.cos(a), 8 + 5.8 * math.sin(a)
                yy = 1.6 + (i % 6) * 2.1
                add(e, x - 0.85, yy, z - 0.85, x + 0.85, yy + 0.45, z + 0.85, uv=[0, 0, 8, 8],
                    rot=("y", 22.5 if i % 2 else -22.5))
            spiral(e, 1.6, 6.2, 2.0, 1.4, 12.8, 28)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 8:
            lotus(e, 12, 6.2, 8, 2.2, 2.6)
            for i in range(9):
                a = 2 * math.pi * i / 9
                orb(e, 8 + 6.4 * math.cos(a), 3.0 + (i % 3) * 2.8, 8 + 6.4 * math.sin(a), 0.85, 1)
            ring(e, 6.6, 0.9, 0.7, 0.7, 20)
            vring(e, 6.2, 8.0, 0.6, 18)
        elif slot == 9:
            lotus(e, 16, 6.4, 10, 2.2, 2.8)
            for i in range(9):
                a = 2 * math.pi * i / 9
                orb(e, 8 + 6.8 * math.cos(a), 2.4 + (i % 4) * 2.4, 8 + 6.8 * math.sin(a), 0.9, 1)
            ring(e, 6.8, 0.9, 0.7, 0.7, 20)
            vring(e, 6.4, 8.0, 0.6, 18)
        else:
            lotus(e, 16, 6.8, 8, 2.4, 3.0)
            petals(e, 9, 4.4, 5.2, 2.2, True)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            vring(e, 6.6, 8.0, 0.7, 20)
            for i in range(9):
                a = 2 * math.pi * i / 9
                orb(e, 8 + 6.2 * math.cos(a), 4.0 + (i % 3) * 3.2, 8 + 6.2 * math.sin(a), 0.9, 1)
            spikes(e, 8, 4.4, 13.8, 2.8, 0.7)

    elif wid == 15:  # 香肠
        if slot == 5:
            add(e, 6.2, 6.0, 6.2, 9.8, 8.2, 9.8, uv=[0, 0, 16, 8])
            add(e, 7.0, 1.4, 7.0, 9.0, 6.0, 9.0, uv=[0, 0, 8, 16])
            for sx in (-1, 1):
                for k in range(3):
                    add(e, 8 + sx * 1.2, 7.12 + k * 0.5, 7.9, 8 + sx * 5.4, 7.42 + k * 0.5, 8.1,
                        uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
            for k in range(4):
                add(e, 3.0 + k * 3.4, 2.0 + k * 1.8, 7.4, 4.2 + k * 3.4, 3.2 + k * 1.8, 8.6, uv=[8, 8, 16, 16])
            spiral(e, 1.6, 5.8, 1.6, 1.6, 11.8, 22)
            vring(e, 5.8, 8.0, 0.5, 16)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 6:
            sausage(e, 1.4, 14.2, 2.8)
            for i in range(8):
                a = 2 * math.pi * i / 8
                spire(e, 8 + 5.4 * math.cos(a), 8 + 5.4 * math.sin(a), 1.0, 7.0, 0.9, 3)
            ring(e, 5.6, 1.0, 0.6, 0.6, 18)
        elif slot == 7:
            sausage(e, 2.0, 13.6, 2.2, -22.5, 6.2)
            sausage(e, 2.0, 13.6, 2.2, 22.5, 9.8)
            vring(e, 6.0, 8.0, 0.6, 18)
            orb(e, 8, 8.0, 8, 1.3, 1)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 8:
            for k in range(3):
                orb(e, 8, 5.0 + k * 3.2, 8.0, 1.25 - k * 0.1, 1)
            for sx in (-1, 1):
                for k in range(2):
                    add(e, 8 + sx * 1.0, 8.6 + k * 2.0, 7.8, 8 + sx * 5.6, 9.2 + k * 2.0, 8.2,
                        uv=[0, 0, 16, 4], rot=("z", -22.5 * sx))
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
            spikes(e, 5, 3.0, 12.4, 2.2, 0.6)
        elif slot == 9:
            for k in range(4):
                w = 3.2 - k * 0.7
                add(e, 8 - w, 3.0 + k * 1.8, 8 - w, 8 + w, 4.6 + k * 1.8, 8 + w,
                    uv=[0, 0, 16, 8], rot=("y", 22.5 * k))
            add(e, 8 - 2.4, 4.0, 8 - 2.4, 8 + 2.4, 6.4, 8 + 2.4, uv=[8, 0, 16, 8])
            ring(e, 6.4, 0.9, 0.7, 0.7, 18)
            vring(e, 6.2, 8.0, 0.6, 18)
            orb(e, 8, 12.4, 8, 1.4, 1)
        else:
            for i in range(8):
                a = -0.4 + i * 0.55
                add(e, 8 + 4.8 * math.cos(a) - 0.9, 2.0 + i * 1.25, 8 + 4.8 * math.sin(a) - 0.9,
                    8 + 4.8 * math.cos(a) + 0.9, 3.2 + i * 1.25, 8 + 4.8 * math.sin(a) + 0.9, uv=[0, 0, 16, 8])
            orb(e, 8, 8.4, 8, 1.5, 2)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            vring(e, 6.4, 8.0, 0.7, 20)
            spikes(e, 7, 3.6, 13.4, 2.4, 0.7)

    else:  # 16 柔骨兔
        if slot == 5:
            rabbit_head(e, 8.4, 1.5)
            for k in range(4):
                add(e, 1.6, 4.0 + k * 2.2, 7.5, 6.4, 4.5 + k * 2.2, 8.5, uv=[0, 0, 16, 4])
            for sx in (-1, 1):
                wings(e, 4.6, 3, 8.8, sx, 22.5)
            spiral(e, 1.6, 5.8, 1.8, 1.6, 12.2, 24)
            vring(e, 5.8, 8.0, 0.5, 16)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 6:
            rabbit_head(e, 8.4, 1.3)
            shield(e, 6.2, 14.0, 1.6)
            vring(e, 6.4, 8.0, 0.7, 20)
            ring(e, 6.2, 0.9, 0.7, 0.7, 18)
            spikes(e, 5, 2.4, 13.6, 2.2, 0.6)
        elif slot == 7:
            chain(e, 1.2, 13.6, 7)
            ring(e, 6.4, 4.0, 0.8, 0.8, 18)
            ring(e, 6.4, 9.0, 0.8, 0.8, 18)
            for sx in (-1, 1):
                add(e, 8 + sx * 1.4 - 0.55, 10.0, 7.4, 8 + sx * 1.4 + 0.55, 15.6, 8.6, uv=[0, 0, 8, 16])
            orb(e, 8, 8.2, 8, 1.4, 1)
        elif slot == 8:
            rabbit_head(e, 8.2, 1.2)
            for k in range(8):
                add(e, 1.6, 2.0 + k * 1.5, 7.2, 14.4, 2.55 + k * 1.5, 8.0, uv=[0, 0, 16, 4],
                    rot=("z", 45 if k % 2 else 22.5))
            vring(e, 6.2, 8.0, 0.5, 16)
            ring(e, 5.8, 1.0, 0.6, 0.6, 16)
        elif slot == 9:
            moon(e, 6.4, 8.6)
            rabbit_head(e, 8.0, 1.1)
            vring(e, 6.8, 8.6, 0.6, 20)
            ring(e, 6.4, 0.9, 0.7, 0.7, 18)
            for i in range(6):
                a = 2 * math.pi * i / 6
                add(e, 8 + 6.4 * math.cos(a) - 0.5, 3.0 + (i % 3) * 2.6, 8 + 6.4 * math.sin(a) - 0.5,
                    8 + 6.4 * math.cos(a) + 0.5, 4.0 + (i % 3) * 2.6, 8 + 6.4 * math.sin(a) + 0.5, uv=[8, 8, 16, 16])
        else:
            moon(e, 6.8, 9.0)
            for k in range(3):
                vring(e, 4.4 + k * 1.4, 8.0, 0.6, 16)
            ring(e, 6.8, 0.9, 0.8, 0.8, 20)
            rabbit_head(e, 6.6, 1.1)
            spikes(e, 8, 5.6, 13.4, 2.8, 0.7)
            orb(e, 8, 13.6, 8, 1.3, 1)
    return e


# ============================================================ 写出 + 注册 + 打包
def build_model(wid, slot, elements):
    return {
        "textures": {"0": f"douluo:item/ult_fx_{wid}_{slot}", "particle": f"douluo:item/ult_fx_{wid}_{slot}"},
        "elements": elements,
        "display": {
            "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.4, 0.4, 0.4]},
            "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]},
            "on_shelf": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1.0, 1.0, 1.0]},
            "thirdperson_righthand": {"rotation": [0, -90, 30], "translation": [0, 2.5, 1.0], "scale": [0.55, 0.55, 0.55]},
            "firstperson_righthand": {"rotation": [0, -90, 20], "translation": [1.5, 1.5, 1.0], "scale": [0.42, 0.42, 0.42]},
        },
    }


def register_overrides():
    data = json.loads(AMI.read_text(encoding="utf-8"))
    cmds = {cmd_of(w, s) for w in range(1, 17) for s in range(5, 11)}
    ovs = [o for o in data["overrides"] if o["predicate"].get("custom_model_data") not in cmds]
    for wid in range(1, 17):
        for slot in range(5, 11):
            ovs.append({"predicate": {"custom_model_data": cmd_of(wid, slot)},
                        "model": f"douluo:item/ult_fx_{wid}_{slot}"})
    ovs.sort(key=lambda o: o["predicate"]["custom_model_data"])
    data["overrides"] = ovs
    AMI.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("overrides", len(ovs), "sorted ok", [o["predicate"]["custom_model_data"] for o in ovs] == sorted(o["predicate"]["custom_model_data"] for o in ovs))


def rebuild_zip():
    tmp = ZIP_DIST.with_suffix(".zip.tmp")
    n = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(RP.iterdir()):
            if p.is_file() and p.name != "desktop.ini":
                z.write(p, p.name)
                n += 1
        base = RP / "assets"
        for p in sorted(base.rglob("*")):
            if p.is_file() and p.name != "desktop.ini" and not p.name.startswith("."):
                z.write(p, "assets/" + p.relative_to(base).as_posix())
                n += 1
    tmp.replace(ZIP_DIST)
    print("zip rebuilt", ZIP_DIST.stat().st_size, n)
    for dst in SYNC_DIRS:
        shutil.copy2(ZIP_DIST, dst)
        print("synced", dst)


def main():
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    total_el = 0
    min_el = 999
    for wid in range(1, 17):
        for slot in range(5, 11):
            elements = build_elements(wid, slot)
            total_el += len(elements)
            min_el = min(min_el, len(elements))
            (MODEL_DIR / f"ult_fx_{wid}_{slot}.json").write_text(
                json.dumps(build_model(wid, slot, elements), ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8")
            make_texture(wid, slot).save(TEX_DIR / f"ult_fx_{wid}_{slot}.png")
    print("built 96 ult models, elements total", total_el, "avg", round(total_el / 96, 1), "min", min_el)
    register_overrides()
    rebuild_zip()


if __name__ == "__main__":
    main()