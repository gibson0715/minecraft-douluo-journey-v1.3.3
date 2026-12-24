# -*- coding: utf-8 -*-
"""v11 特效与界面素材生成器：
1) 16 武魂面板立绘（来自参考图库）
2) 每武魂 7 类实体特效贴图与 3D 道具模型（剑气/法阵/光环/光束/魂力珠/雷霆/冲击）
3) 兽武魂元素铠甲 3D 模型与贴图
4) 把特效/铠甲模型写入 amethyst_shard 的 CustomModelData 覆盖表
所有模型都通过 minecraft:item_display 实体在游戏内显示为真实 3D 实体。
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dl_data import WUHUN

ROOT = r"D:\Users\32088\桌面\mc"
RES = os.path.join(ROOT, "work_gameplay", "resourcepack", "Douluo_Gameplay")
MODELS = os.path.join(RES, "assets", "douluo", "models", "item")
TEX = os.path.join(RES, "assets", "douluo", "textures", "item")
GUI_TEX = os.path.join(RES, "assets", "douluo", "textures", "gui")
VANILLA_MODELS = os.path.join(RES, "assets", "minecraft", "models", "item")
GALLERY = os.path.join(ROOT, "斗罗大陆武魂参考图库")
for d in (MODELS, TEX, GUI_TEX, VANILLA_MODELS):
    os.makedirs(d, exist_ok=True)


def rgb_of(w, bright=1.0):
    r, g, b = w["color"]
    return (min(255, int(255 * r * bright)), min(255, int(255 * g * bright)), min(255, int(255 * b * bright)))


# ---------------------------------------------------------------- 1) 武魂立绘
PORTRAIT_PICKS = {
    1: ("01_昊天锤", "01_武魂_昊天锤_1.jpg"),
    2: ("02_蓝电霸王龙", "14_武魂真身_蓝电霸王龙真身_2.jpg"),
    3: ("03_邪火凤凰", "01_武魂_邪火凤凰_1.jpg"),
    4: ("04_白虎", "01_武魂_邪眸白虎_1.jpg"),
    5: ("05_七杀剑", "19_第6魂技_万剑归宗_1.jpg"),
    6: ("06_六翼天使", "01_武魂_六翼天使_1.jpg"),
    7: ("07_蓝银皇", "01_武魂_蓝银皇_1.jpg"),
    8: ("08_碧磷蛇皇", "01_武魂_碧磷蛇皇_1.jpg"),
    9: ("09_幽冥灵猫", "01_武魂_幽冥灵猫_1.jpg"),
    10: ("10_奇茸通天菊", "01_武魂_奇茸通天菊_1.png"),
    11: ("11_死亡蛛皇", "02_武魂_死亡蛛皇_2.jpg"),
    12: ("12_鬼魅", "02_武魂_鬼魅_2.jpg"),
    13: ("13_七宝琉璃塔", "04_武魂附体_宁荣荣_2.jpg"),
    14: ("14_九心海棠", "06_魂技_范围性全体治疗_1.jpg"),
    15: ("15_香肠", "01_武魂_香肠_1.jpg"),
    16: ("16_柔骨兔", "02_武魂附体_小舞_1.jpg"),
}


def center_crop_square(im, zoom=1.0, y_bias=0.5, x_bias=0.5):
    im = im.convert("RGB")
    w, h = im.size
    side = int(min(w, h) / max(0.35, zoom))
    side = min(side, min(w, h))
    cx = int(w * x_bias)
    cy = int(h * y_bias)
    left = max(0, min(w - side, cx - side // 2))
    top = max(0, min(h - side, cy - side // 2))
    return im.crop((left, top, left + side, top + side)).resize((128, 128), Image.LANCZOS)


def gen_portraits():
    for wid, (folder, fname) in PORTRAIT_PICKS.items():
        src = os.path.join(GALLERY, folder, fname)
        im = Image.open(src)
        # 不同图略作裁切偏移，避免把字幕/水印放进方框
        if wid == 3:
            crop = center_crop_square(im, zoom=1.05, y_bias=0.42)
        elif wid == 4:
            crop = center_crop_square(im, zoom=1.12, y_bias=0.40)
        elif wid == 6:
            crop = center_crop_square(im, zoom=1.08, y_bias=0.45, x_bias=0.46)
        elif wid == 11:
            crop = center_crop_square(im, zoom=1.08, y_bias=0.45, x_bias=0.46)
        elif wid == 12:
            crop = center_crop_square(im, zoom=1.18, y_bias=0.45, x_bias=0.36)
        elif wid == 13:
            crop = center_crop_square(im, zoom=1.12, y_bias=0.42, x_bias=0.5)
        elif wid == 14:
            crop = center_crop_square(im, zoom=1.25, y_bias=0.45, x_bias=0.48)
        elif wid == 15:
            crop = center_crop_square(im, zoom=1.15, y_bias=0.45, x_bias=0.48)
        else:
            crop = center_crop_square(im, zoom=1.04, y_bias=0.48)
        crop.save(os.path.join(GUI_TEX, f"wuhun_portrait_{wid}.png"))
    print("portraits:", len(PORTRAIT_PICKS))


# ---------------------------------------------------------------- 2) 特效贴图
def glow_paste(base, layer, radius=6, strength=1.0):
    blurred = layer.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        a = blurred.split()[3].point(lambda v: int(min(255, v * strength)))
        blurred.putalpha(a)
    base.alpha_composite(blurred)
    base.alpha_composite(layer)


def tex_slash(color, size=128):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 一弯斜向新月剑气：外弧亮白，内弧为武魂色辉光
    cx, cy = 58, 66
    r_out, r_in = 96, 62
    bbox_o = [cx - r_out, cy - r_out, cx + r_out, cy + r_out]
    d.arc(bbox_o, start=-62, end=62, fill=(255, 255, 255, 235), width=10)
    bbox_i = [cx - r_in, cy - r_in, cx + r_in, cy + r_in]
    d.arc(bbox_i, start=-58, end=58, fill=color + (245,), width=16)
    # 第二道细弧与飞散碎光
    d.arc([cx - 84, cy - 84, cx + 84, cy + 84], start=-46, end=50, fill=(255, 255, 255, 150), width=3)
    for ang in (-55, -36, -18, 4, 24, 43, 58):
        a = math.radians(ang)
        r1, r2 = 88, 112
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.95,
                cx + r2 * math.cos(a), cy + r2 * math.sin(a) * 0.95], fill=color + (210,), width=2)
    glow_paste(im, layer, radius=7, strength=1.4)
    return im


def tex_ring(color, size=128):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = cy = size // 2
    for r, wd, col in [(58, 5, color + (245,)), (50, 2, (255, 255, 255, 220)),
                       (42, 2, color + (200,)), (34, 1, color + (130,))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=wd)
    # 环上符文刻度
    for i in range(24):
        a = math.radians(i * 15)
        r1, r2 = 44, 56 if i % 3 == 0 else 50
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)], fill=(255, 255, 255, 230), width=2)
    for i in range(8):
        a = math.radians(i * 45)
        px, py = cx + 28 * math.cos(a), cy + 28 * math.sin(a)
        d.polygon([(px, py - 4), (px + 4, py), (px, py + 4), (px - 4, py)], fill=color + (235,))
    glow_paste(im, layer, radius=5, strength=1.5)
    return im


def tex_circle(color, size=256):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = cy = size // 2
    white = (255, 255, 255, 225)
    for r, wd, col in [(122, 5, color + (240,)), (112, 2, white), (98, 3, color + (220,)),
                       (88, 1, color + (160,)), (72, 2, white), (42, 2, color + (200,))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=wd)
    # 两个交叠三角构成的六芒星法阵
    for rot in (-90, 90):
        pts = []
        for i in range(3):
            a = math.radians(rot + i * 120)
            pts.append((cx + 100 * math.cos(a), cy + 100 * math.sin(a)))
        d.line(pts + [pts[0]], fill=color + (225,), width=4)
        d.line(pts + [pts[0]], fill=white, width=1)
    # 八方刻度与符文点
    for i in range(48):
        a = math.radians(i * 7.5)
        r1, r2 = 100, 110 if i % 4 == 0 else 104
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)], fill=white, width=2 if i % 4 == 0 else 1)
    for i in range(8):
        a = math.radians(i * 45)
        px, py = cx + 80 * math.cos(a), cy + 80 * math.sin(a)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], outline=white, width=2)
    # 中心武魂印记：菱形+交叉
    d.polygon([(cx, cy - 28), (cx + 28, cy), (cx, cy + 28), (cx - 28, cy)], outline=color + (245,), width=3)
    d.line([(cx - 18, cy), (cx + 18, cy)], fill=white, width=3)
    d.line([(cx, cy - 18), (cx, cy + 18)], fill=white, width=3)
    glow_paste(im, layer, radius=5, strength=1.6)
    return im


def tex_beam(color, size=64):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    for y in range(size):
        dist = abs(y - size / 2) / (size / 2)
        if dist > 0.96:
            continue
        core = max(0.0, 1.0 - dist * 2.6)
        halo = max(0.0, 1.0 - dist) ** 1.7
        a = int(min(255, 35 + 220 * halo))
        r = int(min(255, color[0] * halo + 255 * core))
        g = int(min(255, color[1] * halo + 255 * core))
        b = int(min(255, color[2] * halo + 255 * core))
        for x in range(size):
            streak = 0.72 + 0.28 * math.sin(x * 0.55 + y * 0.2)
            px[x, y] = (r, g, b, int(a * streak))
    return im


def tex_orb(color, size=64):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    cx = cy = (size - 1) / 2.0
    maxd = size / 2.0
    for y in range(size):
        for x in range(size):
            dx, dy = x - cx, y - cy
            dist = math.sqrt(dx * dx + dy * dy) / maxd
            if dist > 1.0:
                continue
            core = max(0.0, 1.0 - dist * 2.1)
            halo = max(0.0, 1.0 - dist) ** 1.9
            # 十字星芒
            star = max(0.0, 1.0 - min(abs(dx), abs(dy)) / 2.6 - max(abs(dx), abs(dy)) / maxd * 0.95)
            a = int(min(255, (0.35 + 0.65 * halo + 0.6 * star) * 255))
            r = int(min(255, color[0] * halo + 255 * max(core, star)))
            g = int(min(255, color[1] * halo + 255 * max(core, star)))
            b = int(min(255, color[2] * halo + 255 * max(core, star)))
            px[x, y] = (r, g, b, min(255, a))
    return im


def tex_bolt(color, size=128):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [(64, 4), (52, 26), (72, 40), (46, 64), (70, 80), (50, 100), (64, 124)]
    d.line(pts, fill=color + (255,), width=9, joint="curve")
    d.line(pts, fill=(255, 255, 255, 255), width=4, joint="curve")
    for branch in ([pts[2], (92, 30), (86, 50)], [pts[4], (30, 70), (38, 94)], [pts[1], (30, 12)]):
        d.line(branch, fill=color + (210,), width=4)
        d.line(branch, fill=(255, 255, 255, 220), width=1)
    glow_paste(im, layer, radius=6, strength=1.8)
    return im


def tex_impact(color, size=128):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = cy = size // 2
    for i in range(14):
        a = math.radians(i * 360 / 14 + (i % 2) * 4)
        r1 = 12 + (i % 3) * 8
        r2 = 52 - (i % 4) * 7
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                cx + r2 * math.cos(a), cy + r2 * math.sin(a)],
               fill=(255, 255, 255, 240) if i % 2 == 0 else color + (230,), width=4)
    d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], outline=(255, 255, 255, 230), width=4)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=color + (240,), width=5)
    d.polygon([(cx, cy - 14), (cx + 14, cy), (cx, cy + 14), (cx - 14, cy)], fill=(255, 255, 255, 250))
    glow_paste(im, layer, radius=6, strength=1.6)
    return im


def plane_model(tex_name, orientation="xy", uv="full"):
    """生成单片 3D 平面模型，贴图路径指向 douluo:item/<tex_name>。"""
    face_uv = [0, 0, 16, 16]
    if orientation == "xy":
        # 竖直面，位于 z=8，面向南北（z 轴法线）
        el = {"from": [0, 0, 7.9], "to": [16, 16, 8.1],
              "faces": {"north": {"uv": face_uv, "texture": "#0"},
                        "south": {"uv": face_uv, "texture": "#0"}}}
    elif orientation == "xz":
        # 水平面，位于 y=8，面向上下（y 轴法线）
        el = {"from": [0, 7.9, 0], "to": [16, 8.1, 16],
              "faces": {"up": {"uv": face_uv, "texture": "#0"},
                        "down": {"uv": face_uv, "texture": "#0"}}}
    else:
        raise ValueError(orientation)
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"},
            "elements": [el]}


def beam_model(tex_name):
    # 沿 +Z 延伸的能量柱体，缩放后成为魂技光束实体
    faces = {f: {"uv": [0, 0, 16, 16], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"},
            "elements": [{"from": [5.5, 5.5, 0], "to": [10.5, 10.5, 16], "faces": faces}]}


def orb_model(tex_name):
    # 由多层旋转方晶拼成的立体魂力珠，不是平面贴片
    els = [
        {"from": [5.5, 5.5, 5.5], "to": [10.5, 10.5, 10.5],
         "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
        {"from": [1.5, 7.2, 7.2], "to": [14.5, 8.8, 8.8], "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45},
         "faces": {f: {"uv": [0, 4, 16, 12], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
        {"from": [7.2, 1.5, 7.2], "to": [8.8, 14.5, 8.8], "rotation": {"origin": [8, 8, 8], "axis": "z", "angle": 45},
         "faces": {f: {"uv": [4, 0, 12, 16], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
        {"from": [7.2, 7.2, 1.5], "to": [8.8, 8.8, 14.5], "rotation": {"origin": [8, 8, 8], "axis": "x", "angle": 45},
         "faces": {f: {"uv": [2, 2, 14, 14], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
    ]
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"}, "elements": els}


def cross_model(tex_name, flat="xy"):
    # 十字交叉面，任何角度观看都有体积感（冲击波/雷霆）
    els = []
    if flat == "xy":
        els.append({"from": [0, 0, 7.85], "to": [16, 16, 8.15],
                    "faces": {"north": {"uv": [0, 0, 16, 16], "texture": "#0"},
                              "south": {"uv": [0, 0, 16, 16], "texture": "#0"}}})
        els.append({"from": [7.85, 0, 0], "to": [8.15, 16, 16],
                    "faces": {"west": {"uv": [0, 0, 16, 16], "texture": "#0"},
                              "east": {"uv": [0, 0, 16, 16], "texture": "#0"}}})
    else:
        els.append({"from": [0, 7.85, 0], "to": [16, 8.15, 16],
                    "faces": {"up": {"uv": [0, 0, 16, 16], "texture": "#0"},
                              "down": {"uv": [0, 0, 16, 16], "texture": "#0"}}})
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"}, "elements": els}


FX_KINDS = [
    ("slash", tex_slash, "xy"),
    ("ring", tex_ring, "xz"),
    ("circle", tex_circle, "xz"),
    ("beam", tex_beam, "beam"),
    ("orb", tex_orb, "orb"),
    ("bolt", tex_bolt, "cross"),
    ("impact", tex_impact, "cross"),
]


def gen_fx():
    count = 0
    for w in WUHUN:
        wid = w["id"]
        base = rgb_of(w, 1.0)
        for kind_idx, (kname, fn, orient) in enumerate(FX_KINDS, start=1):
            tex_name = f"fx_{kname}_{wid}"
            img = fn(base)
            img.save(os.path.join(TEX, tex_name + ".png"))
            if orient == "beam":
                model = beam_model(tex_name)
            elif orient == "orb":
                model = orb_model(tex_name)
            elif orient == "cross":
                model = cross_model(tex_name)
            else:
                model = plane_model(tex_name, orient)
            with open(os.path.join(MODELS, tex_name + ".json"), "w", encoding="utf-8") as f:
                json.dump(model, f, ensure_ascii=False, separators=(",", ":"))
            count += 1
    print("fx models:", count)


# ---------------------------------------------------------------- 3) 兽武魂元素铠甲
ARMOR_WUHUN = {2, 3, 4, 6, 8, 9, 11, 12, 16}


def armor_texture(wid, color):
    size = 64
    im = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    px = im.load()
    r, g, b = color
    for y in range(size):
        for x in range(size):
            # 底色 + 斜向鳞片/羽片纹理
            v = 0.72 + 0.18 * math.sin((x + y) * 0.22) + 0.10 * math.sin((x - y) * 0.31)
            if (x // 8 + y // 8) % 2 == 0:
                v += 0.06
            rr = int(min(255, r * v))
            gg = int(min(255, g * v))
            bb = int(min(255, b * v))
            px[x, y] = (rr, gg, bb, 255)
    d = ImageDraw.Draw(im)
    # 鳞片纹路
    for gy in range(0, size, 8):
        for gx in range(0, size, 8):
            off = 4 if (gy // 8) % 2 else 0
            d.arc([gx + off - 4, gy - 2, gx + off + 4, gy + 6], 0, 180, fill=(20, 20, 30, 160), width=1)
            d.arc([gx + off - 4, gy, gx + off + 4, gy + 7], 10, 170, fill=(255, 255, 255, 70), width=1)
    # 高光镶边
    d.rectangle([0, 0, size - 1, size - 1], outline=tuple(min(255, int(c * 1.35)) for c in color) + (255,), width=1)
    return im


def box(x1, y1, z1, x2, y2, z2, uv=(0, 0, 16, 16), rot=None, faces_all=True):
    faces = {}
    for f in ("north", "south", "east", "west", "up", "down"):
        if faces_all:
            faces[f] = {"uv": list(uv), "texture": "#0"}
    el = {"from": [x1, y1, z1], "to": [x2, y2, z2], "faces": faces}
    if rot:
        el["rotation"] = {"origin": [8, 16, 8], "axis": rot[0], "angle": rot[1]}
    return el


def armor_model(wid, tex_name):
    e = []
    # 胸甲前后左右与腰带
    e.append(box(4.2, 13.5, 5.0, 11.8, 23.5, 5.7))
    e.append(box(4.2, 13.5, 10.3, 11.8, 23.5, 11.0))
    e.append(box(3.8, 13.5, 5.8, 4.5, 23.5, 10.2))
    e.append(box(11.5, 13.5, 5.8, 12.2, 23.5, 10.2))
    e.append(box(4.0, 12.2, 4.8, 12.0, 14.0, 11.2))
    # 肩甲 + 上臂
    e.append(box(1.2, 20.5, 5.2, 4.6, 24.2, 10.8))
    e.append(box(11.4, 20.5, 5.2, 14.8, 24.2, 10.8))
    e.append(box(2.0, 13.8, 6.0, 4.4, 20.8, 10.0))
    e.append(box(11.6, 13.8, 6.0, 14.0, 20.8, 10.0))
    # 腿甲与战靴
    e.append(box(4.6, 6.5, 5.8, 7.6, 13.0, 10.2))
    e.append(box(8.4, 6.5, 5.8, 11.4, 13.0, 10.2))
    e.append(box(4.4, 0.2, 5.4, 7.7, 6.6, 10.8))
    e.append(box(8.3, 0.2, 5.4, 11.6, 6.6, 10.8))
    # 头盔护额与后脑（前方留出视野，第一人称不挡视线）
    e.append(box(5.0, 28.6, 5.2, 11.0, 30.2, 10.6))
    e.append(box(5.0, 25.4, 6.0, 5.7, 29.0, 10.6))
    e.append(box(10.3, 25.4, 6.0, 11.0, 29.0, 10.6))
    e.append(box(5.0, 25.4, 9.9, 11.0, 29.0, 10.6))
    e.append(box(5.6, 27.0, 5.25, 10.4, 28.7, 5.75))  # 护额正面

    if wid == 2:  # 蓝电霸王龙：龙角、背脊、龙尾
        e.append(box(4.2, 29.8, 7.6, 5.6, 34.0, 9.2, rot=("z", 18)))
        e.append(box(10.4, 29.8, 7.6, 11.8, 34.0, 9.2, rot=("z", -18)))
        for i in range(4):
            y = 16.5 + i * 2.6
            e.append(box(7.3, y, 10.8, 8.7, y + 1.8, 12.8 - i * 0.2))
        e.append(box(6.8, 8.5, 11.0, 9.2, 11.2, 18.5, rot=("x", 18)))
        e.append(box(7.1, 7.5, 17.6, 8.9, 9.8, 21.5, rot=("x", 35)))
        e.append(box(7.4, 6.2, 20.6, 8.6, 8.0, 23.5, rot=("x", 45)))
    elif wid == 3:  # 邪火凤凰：凤翼与凤冠
        for side in (-1, 1):
            x0 = 0.6 if side < 0 else 15.4
            for k in range(3):
                z = 8.8 + k * 1.0
                y0 = 21.0 - k * 2.2
                x1 = 0.6 if side < 0 else 11.8
                x2 = 4.8 if side < 0 else 15.4
                e.append(box(x1, y0, z, x2, y0 + 2.0, z + 0.7, rot=("z", (14 if side < 0 else -14))))
        e.append(box(7.2, 30.0, 7.0, 8.8, 33.6, 8.8))
        e.append(box(6.4, 30.6, 7.4, 7.2, 32.8, 8.4, rot=("z", 25)))
        e.append(box(8.8, 30.6, 7.4, 9.6, 32.8, 8.4, rot=("z", -25)))
    elif wid == 4:  # 白虎：虎耳、虎爪、虎尾
        e.append(box(4.6, 30.0, 6.6, 6.4, 32.6, 9.2))
        e.append(box(9.6, 30.0, 6.6, 11.4, 32.6, 9.2))
        for side in ((1.6, 4.2), (11.8, 14.4)):
            e.append(box(side[0], 12.2, 4.2, side[1], 13.6, 6.2))
            e.append(box(side[0] + 0.5, 11.8, 3.2, side[0] + 1.2, 12.9, 4.6))
            e.append(box(side[1] - 1.2, 11.8, 3.2, side[1] - 0.5, 12.9, 4.6))
        e.append(box(7.0, 9.5, 11.0, 9.0, 11.4, 16.5, rot=("x", 25)))
        e.append(box(7.3, 8.0, 15.6, 8.7, 10.2, 20.2, rot=("x", 40)))
    elif wid == 6:  # 六翼天使：圣金六翼与光环
        for side in (-1, 1):
            for layer in range(3):
                x0 = 1.0 + layer * 0.5 if side < 0 else 12.0
                y0 = 22.6 - layer * 3.4
                z = 8.4 + layer * 0.8
                span = 5.4 - layer * 0.7
                x1 = (x0 - span + 2.2) if side < 0 else x0
                x2 = (x0 + 2.2) if side < 0 else x0 + span
                if side < 0:
                    e.append(box(max(0.2, x1), y0, z, x2, y0 + 2.2, z + 0.55, rot=("z", 12 + layer * 5)))
                else:
                    e.append(box(x1, y0, z, min(15.8, x2), y0 + 2.2, z + 0.55, rot=("z", -(12 + layer * 5))))
        for k in range(6):
            ang = k * 30
            e.append(box(7.4, 15.2, 6.0, 8.6, 16.4, 10.0, rot=("z", ang)))
        e.append(box(4.5, 32.8, 7.4, 11.5, 33.4, 8.6))
        e.append(box(5.6, 33.4, 7.5, 10.4, 34.0, 8.5))
    elif wid == 8:  # 碧磷蛇皇：蛇首兜帽与颈鳍
        e.append(box(4.0, 27.5, 8.6, 12.0, 32.6, 10.4))
        e.append(box(3.0, 24.2, 8.8, 5.2, 29.0, 11.4))
        e.append(box(10.8, 24.2, 8.8, 13.0, 29.0, 11.4))
        e.append(box(6.0, 30.2, 6.2, 10.0, 31.6, 8.8))
        e.append(box(7.2, 31.6, 5.2, 8.8, 32.8, 7.2, rot=("x", 25)))
        e.append(box(7.0, 8.0, 11.0, 9.0, 10.5, 18.0, rot=("x", 22)))
    elif wid == 9:  # 幽冥灵猫：猫耳与长尾
        e.append(box(4.4, 30.0, 6.4, 6.2, 33.8, 8.8, rot=("z", 10)))
        e.append(box(9.8, 30.0, 6.4, 11.6, 33.8, 8.8, rot=("z", -10)))
        e.append(box(4.8, 31.2, 6.8, 5.8, 34.4, 8.0))
        e.append(box(10.2, 31.2, 6.8, 11.2, 34.4, 8.0))
        e.append(box(7.2, 8.2, 11.0, 8.8, 10.6, 17.0, rot=("x", 28)))
        e.append(box(7.4, 10.2, 16.2, 8.6, 13.0, 21.0, rot=("x", 55)))
    elif wid == 11:  # 死亡蛛皇：六条蛛腿与背甲
        for side in (-1, 1):
            for k in range(3):
                x1 = 5.4 if side < 0 else 10.6
                x2 = 0.4 if side < 0 else 15.6
                y0 = 22.0 - k * 3.0
                if side < 0:
                    e.append(box(x2, y0, 8.2 + k * 0.4, x1, y0 + 1.4, 9.4 + k * 0.4, rot=("z", -28 + k * 12)))
                else:
                    e.append(box(x1, y0, 8.2 + k * 0.4, x2, y0 + 1.4, 9.4 + k * 0.4, rot=("z", 28 - k * 12)))
        e.append(box(6.6, 15.0, 10.8, 9.4, 22.5, 13.4))
        e.append(box(7.2, 22.5, 11.2, 8.8, 27.2, 12.2, rot=("x", 10)))
        e.append(box(4.6, 30.0, 7.4, 5.8, 32.8, 8.8))
        e.append(box(10.2, 30.0, 7.4, 11.4, 32.8, 8.8))
    elif wid == 12:  # 鬼魅：兜帽与鬼影披风
        e.append(box(4.6, 26.0, 9.0, 11.4, 31.4, 10.6))
        e.append(box(4.0, 29.0, 6.0, 5.2, 31.8, 10.2))
        e.append(box(10.8, 29.0, 6.0, 12.0, 31.8, 10.2))
        e.append(box(3.4, 9.5, 10.9, 12.6, 24.2, 11.5, rot=("x", 6)))
        e.append(box(2.4, 14.0, 8.2, 5.0, 22.5, 11.2, rot=("z", 14)))
        e.append(box(11.0, 14.0, 8.2, 13.6, 22.5, 11.2, rot=("z", -14)))
    elif wid == 16:  # 柔骨兔：长兔耳与兔尾绒球
        e.append(box(5.4, 30.0, 6.6, 7.0, 36.8, 8.2, rot=("z", 6)))
        e.append(box(9.0, 30.0, 6.6, 10.6, 36.8, 8.2, rot=("z", -6)))
        e.append(box(5.8, 31.0, 6.5, 6.6, 36.0, 7.3))
        e.append(box(9.4, 31.0, 6.5, 10.2, 36.0, 7.3))
        e.append(box(7.0, 10.6, 10.8, 9.0, 12.6, 13.0))

    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"},
            "elements": e}


def gen_armor():
    count = 0
    for w in WUHUN:
        wid = w["id"]
        if wid not in ARMOR_WUHUN:
            continue
        tex_name = f"fx_armor_{wid}"
        armor_texture(wid, rgb_of(w, 1.0)).save(os.path.join(TEX, tex_name + ".png"))
        with open(os.path.join(MODELS, tex_name + ".json"), "w", encoding="utf-8") as f:
            json.dump(armor_model(wid, tex_name), f, ensure_ascii=False, separators=(",", ":"))
        count += 1
    print("armor models:", count)


# ---------------------------------------------------------------- 4) 注册到 amethyst_shard.json
def register_overrides():
    path = os.path.join(VANILLA_MODELS, "amethyst_shard.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            base = json.load(f)
    else:
        base = {"parent": "minecraft:item/generated",
                "textures": {"layer0": "minecraft:item/amethyst_shard"}, "overrides": []}
    overrides = {o["predicate"]["custom_model_data"]: o["model"] for o in base.get("overrides", [])}
    # 原有覆盖保持不变；新增特效/铠甲模型
    for w in WUHUN:
        wid = w["id"]
        for kid, (kname, _, _) in enumerate(FX_KINDS, start=1):
            overrides[5100 + wid * 10 + kid] = f"douluo:item/fx_{kname}_{wid}"
        if wid in ARMOR_WUHUN:
            overrides[5300 + wid] = f"douluo:item/fx_armor_{wid}"
    base["overrides"] = [{"predicate": {"custom_model_data": cmd}, "model": model}
                         for cmd, model in sorted(overrides.items())]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, separators=(",", ":"))
    print("amethyst_shard overrides:", len(base["overrides"]))


if __name__ == "__main__":
    gen_portraits()
    gen_fx()
    gen_armor()
    register_overrides()
    print("done")