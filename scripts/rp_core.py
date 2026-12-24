# -*- coding: utf-8 -*-
"""资源包核心：程序化 32x32 材质色块绘制、3D 模型构建器、2D 物品图标绘制。"""
import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

PACK_ROOT = Path(__file__).resolve().parent.parent / "resourcepack" / "Douluo_Gameplay"
TEX_DIR = PACK_ROOT / "assets" / "douluo" / "textures" / "item"
MODEL_DIR = PACK_ROOT / "assets" / "douluo" / "models" / "item"


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clamp(v):
    return max(0, min(255, int(v)))


def shade(c, f):
    return tuple(clamp(x * f) for x in c)


def mix(a, b, t):
    return tuple(clamp(a[i] * (1 - t) + b[i] * t) for i in range(3))


def paint_swatch(style, c1, c2, seed=0):
    """返回 32x32 RGB 图像。"""
    rng = random.Random(seed)
    a = np.zeros((32, 32, 3), dtype=np.float32)
    for y in range(32):
        for x in range(32):
            a[y, x] = c1
    img = Image.fromarray(a.astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    if style == "metal":
        for y in range(32):
            f = 0.86 + 0.18 * math.sin(y * 0.55) + rng.uniform(-0.05, 0.05)
            d.line([(0, y), (31, y)], fill=shade(c1, f))
        for x in range(0, 32, 7):
            d.line([(x + 2, 2), (x + 2, 29)], fill=shade(c1, 1.16))
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.55))
        d.line([(1, 1), (30, 1)], fill=shade(c2, 1.0))
        for cx, cy in [(5, 5), (26, 5), (5, 26), (26, 26)]:
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=shade(c2, 0.85), outline=shade(c1, 0.4))
    elif style == "gold":
        for y in range(32):
            t = y / 31.0
            d.line([(0, y), (31, y)], fill=mix(mix(c1, c2, 0.25 + 0.5 * math.sin(t * math.pi)), c2, rng.uniform(0, 0.08)))
        for x in range(-10, 32, 9):
            d.line([(x, 31), (x + 20, 0)], fill=shade(c2, 1.08))
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.5))
    elif style == "wood":
        for x in range(32):
            f = 0.82 + 0.16 * math.sin(x * 0.9) + rng.uniform(-0.06, 0.06)
            d.line([(x, 0), (x, 31)], fill=shade(c1, f))
        for k in range(5):
            x = rng.randint(3, 28)
            d.line([(x, rng.randint(0, 8)), (x + rng.randint(-1, 1), rng.randint(20, 31))], fill=shade(c2, 1.0))
        for y in range(0, 32, 11):
            d.line([(0, y), (31, y)], fill=shade(c1, 0.6))
    elif style == "scale":
        d.rectangle([0, 0, 31, 31], fill=shade(c1, 0.75))
        for row in range(6):
            y = row * 7 - 2
            for col in range(6):
                x = col * 7 + (row % 2) * 4 - 3
                d.pieslice([x, y, x + 11, y + 12], 0, 180, fill=mix(c1, c2, 0.35), outline=shade(c1, 0.45))
                d.arc([x + 1, y + 1, x + 10, y + 11], 200, 260, fill=shade(c2, 1.25))
    elif style == "flame":
        for y in range(32):
            t = 1 - y / 31.0
            for x in range(32):
                n = 0.5 + 0.5 * math.sin(x * 0.5 + y * 0.3 + rng.uniform(-0.7, 0.7))
                col = mix(mix(c1, c2, min(1.0, t * 0.85 + n * 0.35)), (255, 230, 120), max(0.0, t - 0.55) * 1.4)
                img.putpixel((x, y), col)
        d = ImageDraw.Draw(img)
        for k in range(5):
            x = rng.randint(3, 28)
            d.polygon([(x, 31), (x - 3, 20), (x + 1, 12), (x + 3, 22), (x + 2, 31)], fill=mix(c2, (255, 240, 150), 0.5))
    elif style == "feather":
        d.rectangle([0, 0, 31, 31], fill=c1)
        for y in range(32):
            for x in range(32):
                dy = abs(x - 16)
                col = mix(c1, c2, min(1.0, dy / 15.0) * 0.8 + (0.15 if (y + x) % 6 < 3 else 0))
                img.putpixel((x, y), col)
        d = ImageDraw.Draw(img)
        d.line([(16, 0), (16, 31)], fill=shade(c2, 1.2), width=2)
        for y in range(4, 32, 4):
            d.line([(16, y), (2, y - 4)], fill=shade(c2, 0.85))
            d.line([(16, y), (30, y - 4)], fill=shade(c2, 0.85))
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.55))
    elif style == "cloth":
        for y in range(32):
            for x in range(32):
                f = 0.85 + 0.15 * ((x // 2 + y // 2) % 2) + rng.uniform(-0.05, 0.05)
                img.putpixel((x, y), shade(c1, f))
        d = ImageDraw.Draw(img)
        for y in range(0, 32, 8):
            d.line([(0, y), (31, y)], fill=shade(c2, 1.0))
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.5))
    elif style == "bone":
        for y in range(32):
            for x in range(32):
                img.putpixel((x, y), shade(c1, 0.92 + 0.1 * math.sin(x * 0.4 + y * 0.2) + rng.uniform(-0.04, 0.04)))
        d = ImageDraw.Draw(img)
        for k in range(4):
            x, y = rng.randint(2, 28), rng.randint(2, 28)
            d.line([(x, y), (x + rng.randint(-6, 6), y + rng.randint(3, 8))], fill=shade(c2, 0.85))
        d.rectangle([0, 0, 31, 31], outline=shade(c2, 0.8))
    elif style == "crystal":
        d.rectangle([0, 0, 31, 31], fill=shade(c1, 0.7))
        polys = [([(0, 0), (16, 0), (8, 14)], 1.15), ([(16, 0), (31, 0), (25, 16), (8, 14)], 0.85),
                 ([(0, 0), (8, 14), (0, 22)], 0.95), ([(0, 22), (8, 14), (17, 31), (0, 31)], 0.75),
                 ([(8, 14), (25, 16), (31, 31), (17, 31)], 1.1), ([(25, 16), (31, 0), (31, 31)], 0.9)]
        for poly, f in polys:
            col = mix(shade(c1, f), shade(c2, f), 0.35 if f > 1 else 0.1)
            d.polygon(poly, fill=col)
        for poly, _ in polys:
            d.line(poly + [poly[0]], fill=shade(c2, 1.25))
    elif style == "glow":
        for y in range(32):
            for x in range(32):
                r = math.hypot(x - 15.5, y - 15.5) / 22.0
                img.putpixel((x, y), mix(c2, c1, min(1.0, r * 1.25)))
        d = ImageDraw.Draw(img)
        d.ellipse([11, 11, 20, 20], fill=shade(c2, 1.15))
    elif style == "rune":
        d.rectangle([0, 0, 31, 31], fill=shade(c1, 0.75))
        for y in range(0, 32, 4):
            d.line([(0, y), (31, y)], fill=shade(c1, 0.95))
        for k in range(3):
            cx, cy = 6 + k * 9, 8 + (k % 2) * 10
            d.rectangle([cx, cy, cx + 6, cy + 6], outline=c2)
            d.line([(cx, cy + 3), (cx + 6, cy + 3)], fill=c2)
            d.line([(cx + 3, cy), (cx + 3, cy + 6)], fill=c2)
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.45))
    elif style == "gem":
        d.rectangle([0, 0, 31, 31], fill=shade(c1, 0.55))
        d.polygon([(16, 1), (30, 10), (24, 30), (8, 30), (2, 10)], fill=c1, outline=shade(c2, 1.1))
        d.polygon([(16, 1), (22, 11), (16, 16), (10, 11)], fill=shade(c2, 1.1))
        d.polygon([(2, 10), (10, 11), (8, 30)], fill=shade(c1, 0.8))
        d.polygon([(30, 10), (22, 11), (24, 30)], fill=shade(c1, 1.2))
        d.line([(16, 16), (16, 30)], fill=shade(c1, 0.6))
    elif style == "fur":
        for y in range(32):
            for x in range(32):
                f = 0.85 + 0.2 * math.sin(x * 1.3 + y * 0.2) + rng.uniform(-0.08, 0.08)
                img.putpixel((x, y), shade(c1, f))
        d = ImageDraw.Draw(img)
        for k in range(28):
            x, y = rng.randint(0, 31), rng.randint(0, 31)
            d.line([(x, y), (x + rng.randint(-1, 1), y + rng.randint(2, 4))], fill=shade(c2, 0.8))
    elif style == "skin":
        for y in range(32):
            for x in range(32):
                f = 0.95 + 0.08 * math.sin(y * 0.2) + rng.uniform(-0.02, 0.02)
                img.putpixel((x, y), shade(c1, f))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 31, 31], outline=shade(c2, 1.0))
    elif style == "leaf":
        d.rectangle([0, 0, 31, 31], fill=c1)
        for i in range(0, 32, 6):
            d.line([(0, i), (31, i + 12)], fill=shade(c2, 0.85))
        d.line([(16, 0), (16, 31)], fill=shade(c2, 1.3), width=2)
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.55))
    elif style == "petal":
        for y in range(32):
            for x in range(32):
                t = y / 31.0
                col = mix(c2, c1, t)
                col = mix(col, (255, 255, 255), max(0.0, 1 - abs(x - 16) / 7.0) * 0.18)
                img.putpixel((x, y), col)
        d = ImageDraw.Draw(img)
        for x in [8, 15, 23]:
            d.line([(x, 2), (x + (x - 16) // 4, 30)], fill=shade(c2, 0.9))
        d.rectangle([0, 0, 31, 31], outline=shade(c2, 0.8))
    elif style == "eye":
        d.rectangle([0, 0, 31, 31], fill=shade(c1, 0.25))
        d.ellipse([2, 6, 29, 25], fill=c2)
        d.ellipse([9, 8, 22, 23], fill=shade(c1, 0.35))
        d.ellipse([14, 9, 17, 23], fill=(10, 10, 10))
        d.ellipse([8, 9, 11, 12], fill=(255, 255, 255))
    elif style == "ice":
        d.rectangle([0, 0, 31, 31], fill=c1)
        for k in range(14):
            x, y = rng.randint(0, 31), rng.randint(0, 31)
            d.polygon([(x, y), (x + rng.randint(4, 12), y + rng.randint(-4, 4)), (x + rng.randint(-2, 6), y + rng.randint(4, 12))],
                      fill=mix(c1, c2, rng.uniform(0.2, 0.9)))
        for _ in range(3):
            x, y = rng.randint(0, 31), rng.randint(0, 31)
            d.line([(x, y), (x + rng.randint(-10, 10), y + rng.randint(-10, 10))], fill=(240, 252, 255))
        d.rectangle([0, 0, 31, 31], outline=shade(c2, 0.9))
    elif style == "lava":
        d.rectangle([0, 0, 31, 31], fill=c1)
        for _ in range(6):
            pts = [(rng.randint(0, 31), rng.randint(0, 31)) for _ in range(3)]
            d.line(pts, fill=c2, width=rng.choice([1, 2]))
            for p in pts:
                d.ellipse([p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1], fill=(255, 220, 120))
    elif style == "dark":
        for y in range(32):
            for x in range(32):
                f = 0.8 + 0.3 * math.sin(x * 0.3 + y * 0.25) + rng.uniform(-0.05, 0.05)
                img.putpixel((x, y), mix(shade(c1, f), c2, 0.2 + 0.15 * math.sin(x * 0.4)))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.4))
    elif style == "porcelain":
        d.rectangle([0, 0, 31, 31], fill=c1)
        for y in range(32):
            t = y / 31.0
            d.line([(0, y), (31, y)], fill=mix(c1, (255, 255, 255), 0.25 + 0.25 * math.sin(t * math.pi)))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 31, 6], fill=c2)
        d.rectangle([0, 26, 31, 31], fill=c2)
        d.line([(3, 9), (28, 9)], fill=shade(c2, 0.8))
        d.rectangle([0, 0, 31, 31], outline=shade(c1, 0.65))
    elif style == "stripes":
        d.rectangle([0, 0, 31, 31], fill=c1)
        for x in range(-32, 40, 9):
            d.polygon([(x, 0), (x + 4, 0), (x + 28, 31), (x + 24, 31)], fill=c2)
    elif style == "grain":
        for y in range(32):
            for x in range(32):
                f = 0.9 + 0.14 * math.sin(x * 0.7 + y * 0.15) + rng.uniform(-0.04, 0.04)
                img.putpixel((x, y), shade(c1, f))
        d = ImageDraw.Draw(img)
        for k in range(6):
            d.line([(2, k * 5 + 2), (30, k * 5 + 2)], fill=shade(c2, 1.0))
    else:
        d.rectangle([0, 0, 31, 31], fill=c1)
        d.rectangle([0, 0, 31, 31], outline=shade(c2, 1.0))
    return img


class Model:
    """Minecraft JSON 模型构建器（单一材质图集，8x8 个 32px 色块）。"""

    def __init__(self, key, gui_rotation=(30, 225, 0), gui_scale=0.62, fixed_scale=1.0):
        self.key = key
        self.mats = {}
        self.els = []
        self.gui_rotation = gui_rotation
        self.gui_scale = gui_scale
        self.fixed_scale = fixed_scale

    def mat(self, name, style, c1, c2):
        if name not in self.mats:
            idx = len(self.mats)
            if idx >= 64:
                raise RuntimeError("too many materials in " + self.key)
            self.mats[name] = (idx, style, hexrgb(c1), hexrgb(c2))
        return name

    def uv(self, mat):
        idx = self.mats[mat][0]
        col, row = idx % 8, idx // 8
        return [col * 2, row * 2, col * 2 + 2, row * 2 + 2]

    def box(self, mat, frm, to, rot=None, face_mats=None, name=None):
        faces = {}
        for f in ["north", "south", "east", "west", "up", "down"]:
            m = (face_mats or {}).get(f, mat)
            faces[f] = {"uv": self.uv(m), "texture": "#0"}
        el = {"from": [round(float(v), 3) for v in frm], "to": [round(float(v), 3) for v in to], "faces": faces}
        if rot:
            origin, axis, angle = rot
            el["rotation"] = {"origin": [round(float(v), 3) for v in origin], "axis": axis, "angle": round(float(angle), 1), "rescale": False}
        self.els.append(el)
        return el

    def sym(self, mat, frm, to, **kw):
        self.box(mat, frm, to, **kw)
        f2 = [16 - to[0], frm[1], frm[2]]
        t2 = [16 - frm[0], to[1], to[2]]
        self.box(mat, f2, t2, **kw)

    def save(self):
        TEX_DIR.mkdir(parents=True, exist_ok=True)
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        atlas = Image.new("RGB", (256, 256), (0, 0, 0))
        for name, (idx, style, c1, c2) in self.mats.items():
            sw = paint_swatch(style, c1, c2, seed=idx * 131 + len(name))
            col, row = idx % 8, idx // 8
            atlas.paste(sw, (col * 32, row * 32))
        atlas.save(TEX_DIR / f"{self.key}.png")
        data = {
            "textures": {"0": f"douluo:item/{self.key}", "particle": f"douluo:item/{self.key}"},
            "elements": self.els,
            "display": {
                "gui": {"rotation": list(self.gui_rotation), "translation": [0, 0, 0], "scale": [self.gui_scale] * 3},
                "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.4, 0.4, 0.4]},
                "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [self.fixed_scale] * 3},
                "on_shelf": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [self.fixed_scale] * 3},
                "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
                "firstperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 1, 0], "scale": [0.5, 0.5, 0.5]},
            },
        }
        (MODEL_DIR / f"{self.key}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


# ------------------------------------------------------------------ 2D 物品图标（64x64）
def new_icon():
    return Image.new("RGBA", (64, 64), (0, 0, 0, 0))


def save_icon(img, name, scale=1):
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    img = img.resize((64, 64), Image.LANCZOS) if scale != 1 else img
    img.save(TEX_DIR / f"{name}.png")
    (MODEL_DIR / f"{name}.json").write_text(json.dumps({
        "parent": "minecraft:item/generated", "textures": {"layer0": f"douluo:item/{name}"},
        "display": {"gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]}}
    }, ensure_ascii=False), encoding="utf-8")


def outline(d, box, fill, oc=(20, 16, 24, 255), w=2):
    d.rectangle(box, fill=fill, outline=oc, width=w)


def draw_coin(color, dark, symbol):
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.ellipse([4, 4, 60, 60], fill=dark, outline=(25, 20, 18, 255), width=3)
    d.ellipse([8, 8, 56, 56], fill=color, outline=shade(color, 0.6) + (255,), width=2)
    d.ellipse([14, 14, 50, 50], fill=shade(color, 0.88) + (255,), outline=shade(dark, 1.1) + (255,), width=2)
    d.ellipse([20, 20, 44, 44], fill=color, outline=dark + (255,), width=2)
    try:
        d.text((28, 20), symbol, fill=(40, 30, 16, 255))
    except Exception:
        pass
    d.arc([13, 13, 51, 51], 200, 270, fill=(255, 255, 240, 220), width=3)
    return img


def draw_potion(liquid, shine=True):
    img = new_icon()
    d = ImageDraw.Draw(img)
    # 瓶身
    d.ellipse([12, 24, 52, 60], fill=(225, 240, 250, 235), outline=(30, 35, 45, 255), width=3)
    d.ellipse([16, 34, 48, 56], fill=liquid + (245,), outline=shade(liquid, 0.6) + (255,), width=2)
    d.arc([20, 36, 44, 54], 200, 260, fill=(255, 255, 255, 220), width=3)
    # 瓶颈与瓶塞
    d.rectangle([25, 14, 39, 30], fill=(225, 240, 250, 240), outline=(30, 35, 45, 255), width=2)
    d.rectangle([23, 8, 41, 15], fill=(120, 78, 42, 255), outline=(35, 22, 12, 255), width=2)
    d.rectangle([27, 4, 37, 9], fill=(160, 108, 60, 255), outline=(35, 22, 12, 255), width=2)
    # 标签
    d.rectangle([22, 42, 42, 52], fill=(245, 232, 190, 250), outline=(90, 65, 35, 255), width=1)
    d.line([(26, 47), (38, 47)], fill=shade(liquid, 0.5) + (255,), width=2)
    return img


def draw_ring(color, gem):
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.ellipse([8, 20, 56, 60], outline=(30, 24, 18, 255), width=10)
    d.ellipse([10, 22, 54, 58], outline=color + (255,), width=6)
    d.arc([12, 24, 52, 56], 200, 290, fill=(255, 255, 245, 230), width=2)
    d.polygon([(32, 6), (43, 18), (32, 28), (21, 18)], fill=gem + (255,), outline=(25, 20, 30, 255))
    d.line([(32, 7), (32, 27)], fill=(255, 255, 255, 180), width=1)
    return img


def draw_scroll(color, mark):
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.rectangle([12, 14, 52, 54], fill=(242, 226, 188, 255), outline=(80, 55, 30, 255), width=3)
    d.rectangle([8, 10, 56, 18], fill=(190, 150, 90, 255), outline=(70, 45, 20, 255), width=2)
    d.rectangle([8, 50, 56, 58], fill=(190, 150, 90, 255), outline=(70, 45, 20, 255), width=2)
    d.rectangle([18, 22, 46, 26], fill=color + (255,))
    d.rectangle([18, 32, 42, 36], fill=shade(color, 0.8) + (255,))
    d.rectangle([18, 42, 38, 46], fill=shade(color, 0.8) + (255,))
    d.ellipse([38, 28, 50, 40], fill=mark + (255,), outline=(40, 30, 20, 255))
    return img


def draw_gem(color, light=None):
    img = new_icon()
    d = ImageDraw.Draw(img)
    light = light or mix(color, (255, 255, 255), 0.4)
    d.polygon([(32, 5), (56, 22), (46, 58), (18, 58), (8, 22)], fill=color + (255,), outline=(20, 20, 30, 255))
    d.polygon([(32, 6), (40, 22), (32, 34), (24, 22)], fill=light + (255,))
    d.polygon([(9, 22), (24, 24), (18, 57)], fill=shade(color, 0.8) + (255,))
    d.polygon([(55, 22), (40, 24), (46, 57)], fill=shade(color, 1.15) + (255,))
    d.line([(32, 34), (32, 57)], fill=shade(color, 0.55) + (255,), width=2)
    return img


def draw_bone():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.line([(20, 44), (44, 20)], fill=(30, 25, 20, 255), width=12)
    d.line([(20, 44), (44, 20)], fill=(238, 230, 208, 255), width=8)
    for cx, cy in [(19, 43), (13, 47), (23, 51), (45, 21), (51, 17), (41, 13)]:
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(238, 230, 208, 255), outline=(60, 50, 35, 255), width=2)
    d.line([(26, 38), (38, 26)], fill=(255, 255, 245, 230), width=2)
    return img


def draw_herb():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.line([(32, 58), (32, 30)], fill=(60, 120, 50, 255), width=4)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        cx, cy = 32 + 14 * math.cos(rad), 28 + 14 * math.sin(rad)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(245, 200, 80, 255), outline=(110, 60, 20, 255), width=2)
    d.ellipse([24, 20, 40, 36], fill=(255, 236, 150, 255), outline=(140, 80, 20, 255), width=2)
    d.polygon([(20, 48), (10, 38), (26, 42)], fill=(80, 160, 70, 255), outline=(30, 70, 30, 255))
    d.polygon([(44, 48), (54, 38), (38, 42)], fill=(80, 160, 70, 255), outline=(30, 70, 30, 255))
    return img


def draw_bolt():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.rectangle([8, 20, 56, 44], fill=(90, 75, 60, 255), outline=(25, 20, 15, 255), width=3)
    for x in range(14, 54, 8):
        d.rectangle([x, 22, x + 4, 42], fill=(160, 140, 110, 255))
        d.line([(x + 2, 14), (x + 2, 50)], fill=(220, 220, 230, 255), width=2)
        d.polygon([(x, 14), (x + 4, 14), (x + 2, 7)], fill=(230, 235, 245, 255), outline=(40, 40, 50, 255))
    d.line([(8, 32), (56, 32)], fill=(190, 170, 140, 255), width=2)
    return img


def draw_shulker_ring():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.ellipse([10, 22, 54, 58], outline=(25, 18, 35, 255), width=8)
    d.ellipse([12, 24, 52, 56], outline=(150, 110, 235, 255), width=5)
    d.ellipse([22, 12, 42, 30], fill=(200, 170, 255, 255), outline=(40, 25, 70, 255), width=3)
    d.ellipse([28, 16, 36, 24], fill=(255, 255, 255, 220))
    d.arc([15, 27, 49, 53], 200, 280, fill=(255, 255, 255, 200), width=2)
    return img


def draw_shell():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.ellipse([8, 18, 56, 56], fill=(80, 200, 220, 255), outline=(15, 50, 65, 255), width=3)
    d.pieslice([14, 22, 50, 52], 180, 360, fill=(190, 245, 250, 255), outline=(15, 50, 65, 255))
    for x in [22, 28, 34, 40]:
        d.arc([x - 12, 26, x + 12, 56], 200, 340, fill=(30, 100, 120, 220), width=2)
    d.ellipse([28, 10, 36, 20], fill=(240, 250, 255, 255), outline=(15, 50, 65, 255))
    return img


def draw_badge():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.polygon([(32, 4), (54, 16), (54, 40), (32, 60), (10, 40), (10, 16)], fill=(235, 195, 70, 255), outline=(70, 45, 10, 255))
    d.polygon([(32, 11), (47, 20), (47, 37), (32, 51), (17, 37), (17, 20)], fill=(120, 80, 190, 255), outline=(30, 20, 60, 255))
    d.ellipse([24, 22, 40, 38], fill=(255, 230, 120, 255), outline=(90, 50, 10, 255))
    d.text((27, 24), "魂", fill=(60, 30, 10, 255))
    return img


def draw_hunt_token():
    img = new_icon()
    d = ImageDraw.Draw(img)
    d.polygon([(32, 4), (54, 32), (32, 60), (10, 32)], fill=(50, 130, 80, 255), outline=(15, 50, 30, 255))
    d.polygon([(32, 10), (47, 32), (32, 53), (17, 32)], fill=(30, 90, 55, 255), outline=(190, 230, 180, 255))
    d.ellipse([25, 22, 39, 42], fill=(220, 240, 220, 255), outline=(30, 70, 40, 255), width=2)
    d.ellipse([28, 27, 31, 30], fill=(20, 30, 20, 255))
    d.ellipse([34, 27, 37, 30], fill=(20, 30, 20, 255))
    d.polygon([(29, 38), (32, 44), (35, 38)], fill=(200, 60, 60, 255))
    return img


def draw_silver_coin():
    return draw_coin((215, 220, 228), (130, 140, 155), "银")


def draw_copper_coin():
    return draw_coin((205, 130, 80), (120, 65, 35), "铜")


def draw_gold_coin():
    return draw_coin((245, 200, 70), (150, 100, 25), "金")