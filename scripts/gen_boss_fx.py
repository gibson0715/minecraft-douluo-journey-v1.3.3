# -*- coding: utf-8 -*-
"""v17 Boss 专属魂技 / 六翼天使特效资源生成。

生成 CMD 5600~5799 段的 item_display 特效模型：
  5600 + bossIdx*10 + shapeIdx
  shape: 0 circle(地面法阵) 1 ring(扩散环) 2 slash(斩击弧) 3 orb(魂力珠) 4 beam(光束)
         5 pillar(光柱) 6 spike(地刺/冰刺/骨刺) 7 wave(巨浪/冲击波面) 8 special(专属象形：锤/三叉戟/骨龙/蛛网…)
  w6 天使专属：5750 圣剑，5751 金羽
同时把 override 追加到 amethyst_shard.json（不覆盖已有条目）。
"""
import json
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

from rp_core import PACK_ROOT, TEX_DIR, MODEL_DIR

CBASE = 5600


def C(cmd):
    return cmd


# key, 缩写(文件名用), 主色, 亮色, 点缀色, 专属名, 类型
BOSS_FX_DEFS = [
    ("titan_ape", "ta", (196, 128, 54), (255, 214, 130), (126, 78, 34), "fissure"),
    ("azure_bull_python", "ap", (64, 196, 214), (190, 248, 255), (26, 110, 150), "serpent"),
    ("ice_scorpion", "is", (150, 226, 246), (236, 252, 255), (48, 122, 168), "icicle"),
    ("deep_sea_whale", "dw", (42, 96, 212), (140, 204, 255), (18, 40, 110), "whirlpool"),
    ("hu_lie_na", "hl", (255, 112, 170), (255, 210, 230), (150, 50, 110), "foxtail"),
    ("xie_yue", "xy", (168, 196, 255), (240, 246, 255), (70, 96, 180), "moonblade"),
    ("yan", "yn", (255, 124, 44), (255, 226, 150), (156, 44, 16), "flame"),
    ("gu_rong", "gr", (206, 202, 232), (246, 244, 255), (104, 92, 150), "bonedragon"),
    ("tang_hao", "th", (226, 176, 64), (255, 240, 180), (120, 78, 30), "hammer"),
    ("bo_sai_xi", "bx", (88, 184, 255), (214, 242, 255), (232, 196, 96), "trident"),
    ("tang_chen", "tc", (200, 34, 48), (255, 150, 130), (64, 12, 20), "asura"),
    ("tang_san", "ts", (92, 140, 255), (196, 224, 255), (52, 84, 190), "vine"),
    ("bi_dong", "bd", (170, 84, 232), (240, 210, 255), (70, 26, 110), "web"),
]

SHAPES = ["circle", "ring", "slash", "orb", "beam", "pillar", "spike", "wave"]
W6_EXTRA = [("angel_sword", (226, 190, 98), (255, 248, 214), (150, 116, 44)),
            ("angel_feather", (228, 208, 150), (255, 252, 236), (150, 130, 80))]


def rgba(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), int(a))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def glow(base, layer, radius=6, strength=1.25):
    blurred = layer.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        al = blurred.split()[3].point(lambda v: int(min(255, v * strength)))
        blurred.putalpha(al)
    base.alpha_composite(blurred)
    base.alpha_composite(layer)


def new_tex(size=128):
    return Image.new("RGBA", (size, size), (0, 0, 0, 0))


def _spark(d, x, y, col, r=2):
    d.line([x - r * 2, y, x + r * 2, y], fill=col, width=1)
    d.line([x, y - r * 2, x, y + r * 2], fill=col, width=1)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def tex_circle(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    cx = cy = 64
    # 外圈双环
    for r, wd, c in [(60, 2, rgba(light, 230)), (56, 4, rgba(color, 240)), (49, 1, rgba(light, 180))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=wd)
    # 符文刻度：12 根径向短线 + 小菱形
    for i in range(12):
        a = math.radians(i * 30)
        x1, y1 = cx + 50 * math.cos(a), cy + 50 * math.sin(a)
        x2, y2 = cx + 58 * math.cos(a), cy + 58 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=rgba(light, 240), width=2)
        if i % 2 == 0:
            px, py = cx + 44 * math.cos(a), cy + 44 * math.sin(a)
            d.polygon([(px, py - 3), (px + 2, py), (px, py + 3), (px - 2, py)], fill=rgba(light, 235))
    # 内层六芒星（两个三角） + 中心小环
    def star(rot, r, c):
        pts = [(cx + r * math.cos(math.radians(rot + k * 120)), cy + r * math.sin(math.radians(rot + k * 120))) for k in range(3)]
        d.polygon(pts, outline=c)
        d.line(pts + [pts[0]], fill=c, width=2)
    star(-90, 40, rgba(color, 235))
    star(90, 40, rgba(color, 235))
    d.ellipse([cx - 31, cy - 31, cx + 31, cy + 31], outline=rgba(light, 220), width=1)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], outline=rgba(light, 250), width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=rgba(light, 255))
    for k in range(8):
        a = math.radians(k * 45 + 22)
        _spark(d, cx + 36 * math.cos(a), cy + 36 * math.sin(a), rgba(light, 180), 1)
    glow(im, layer, radius=4, strength=1.4)
    return im


def tex_ring(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    cx = cy = 64
    for r, wd, c in [(60, 2, rgba(color, 160)), (54, 6, rgba(light, 245)), (47, 3, rgba(color, 235)),
                     (40, 1, rgba(light, 150))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=wd)
    for k in range(24):
        a = math.radians(k * 15)
        x1, y1 = cx + 49 * math.cos(a), cy + 49 * math.sin(a)
        x2, y2 = cx + 57 * math.cos(a), cy + 57 * math.sin(a)
        d.line([x1, y1, x2, y2], fill=rgba(light, 210 if k % 2 else 120), width=2)
    glow(im, layer, radius=6, strength=1.6)
    return im


def tex_slash(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    cx, cy = 58, 66
    for r, wd, c in [(98, 6, rgba(color, 235)), (92, 9, rgba(light, 250)), (82, 4, rgba(color, 200)),
                     (74, 1, rgba(light, 140))]:
        d.arc([cx - r, cy - r, cx + r, cy + r], start=-64, end=64, fill=c, width=wd)
    for ang in (-58, -44, -30, -16, -2, 12, 26, 40, 54):
        a = math.radians(ang)
        r1, r2 = 84, 116 + (ang % 7)
        d.line([cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.96,
                cx + r2 * math.cos(a), cy + r2 * math.sin(a) * 0.96], fill=rgba(color, 230), width=2)
    _spark(d, 26, 112, rgba(light, 230), 2)
    glow(im, layer, radius=7, strength=1.5)
    return im


def tex_orb(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    cx = cy = 64
    for r in range(58, 0, -1):
        t = 1.0 - r / 58.0
        if t < 0.45:
            c = mix(color, light, t / 0.45)
        else:
            c = mix(light, (255, 255, 255), (t - 0.45) / 0.55)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgba(c, int(60 + 180 * t)))
    # 十字星芒
    d.polygon([(cx, 2), (cx + 5, cy - 5), (120, cy), (cx + 5, cy + 5), (cx, 122), (cx - 5, cy + 5), (8, cy), (cx - 5, cy - 5)],
              fill=rgba(light, 200))
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 255, 255, 250))
    for k in range(6):
        a = math.radians(k * 60 + 15)
        _spark(d, cx + 38 * math.cos(a), cy + 38 * math.sin(a), rgba(light, 210), 2)
    glow(im, layer, radius=7, strength=1.5)
    return im


def tex_beam(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    # 竖向能量流：中间最亮，两侧发光
    for x in range(S):
        t = 1.0 - abs(x - 64) / 64.0
        if t <= 0:
            continue
        c = mix(color, light, max(0.0, (t - 0.35) / 0.65))
        a = int(40 + 210 * (t ** 1.4))
        d.line([x, 0, x, S], fill=rgba(c, a))
    for yy in range(0, 128, 16):
        d.polygon([(64, yy + 2), (72, yy + 8), (64, yy + 14), (56, yy + 8)], outline=rgba((255, 255, 255), 180))
    d.line([64, 0, 64, 128], fill=(255, 255, 255, 150), width=3)
    glow(im, layer, radius=5, strength=1.3)
    return im


def tex_pillar(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    # 底部最亮，向上渐隐；两侧聚光
    for y in range(S):
        t = 1.0 - y / (S - 1.0)
        for x in range(S):
            hx = 1.0 - abs(x - 64) / 60.0
            if hx <= 0:
                continue
            v = (hx ** 1.7) * (0.35 + 0.65 * t)
            if v < 0.04:
                continue
            c = mix(color, light, min(1.0, (hx + t) * 0.62))
            a = int(min(255, 40 + 230 * v))
            layer.putpixel((x, y), rgba(c, a))
    for i in range(5):
        x = 22 + i * 21
        d.line([x, 0, x + 4, S], fill=rgba(light, 90), width=1)
    for yy in range(24, 128, 26):
        _spark(d, 64, yy, rgba((255, 255, 255), 190), 2)
    im.alpha_composite(layer)
    glow(im, im.copy(), radius=4, strength=0.6)
    return im


def tex_spike(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    # 尖刺轮廓（底部宽、顶部尖），用作十字交叉面
    d.polygon([(64, 4), (88, 108), (104, 124), (64, 116), (24, 124), (40, 108)], fill=rgba(color, 235))
    d.polygon([(64, 8), (74, 96), (64, 114), (54, 96)], fill=rgba(light, 245))
    d.line([(64, 6), (64, 116)], fill=(255, 255, 255, 230), width=2)
    for y in (40, 68, 94):
        w = 6 + (y / 128.0) * 14
        d.line([(64 - w, y), (64 + w, y + 4)], fill=rgba(accent, 190), width=2)
    glow(im, layer, radius=5, strength=1.35)
    return im


def tex_wave(color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    # 横向巨浪面：底边平直，上缘卷浪
    d.polygon([(2, 122), (18, 70), (40, 34), (64, 18), (88, 34), (110, 70), (126, 122)], fill=rgba(color, 200))
    d.polygon([(10, 118), (28, 72), (48, 44), (64, 32), (80, 44), (100, 72), (118, 118)], fill=rgba(light, 215))
    for k in range(5):
        x0 = 22 + k * 21
        d.arc([x0 - 16, 58 + (k % 2) * 8, x0 + 16, 108], start=200, end=340, fill=rgba((255, 255, 255), 200), width=3)
    for k in range(7):
        _spark(d, 16 + k * 16, 40 - (k % 3) * 9, rgba(light, 210), 2)
    glow(im, layer, radius=6, strength=1.4)
    return im


# ---------------------------------------------------------------- 专属象形特效
def _poly(d, pts, fill, outline=None, width=1):
    d.polygon(pts, fill=fill, outline=outline)
    if outline:
        d.line(pts + [pts[0]], fill=outline, width=width)


def tex_special(kind, color, light, accent):
    S = 128
    im, layer = new_tex(S), new_tex(S)
    d = ImageDraw.Draw(layer)
    cx = cy = 64
    if kind == "fissure":
        # 泰坦巨猿：龟裂地缝 + 崩飞岩块
        for k in range(8):
            a = math.radians(k * 45 + 10)
            pts = [(cx, cy)]
            r = 14
            while r < 60:
                jit = math.radians((7 if (r // 14) % 2 else -8) + k * 3)
                pts.append((cx + r * math.cos(a + jit * 0.15), cy + r * math.sin(a + jit * 0.15)))
                r += 13
            d.line(pts, fill=rgba(color, 240), width=3)
            d.line([(p[0] + 1, p[1] + 1) for p in pts], fill=rgba(light, 200), width=1)
        for k in range(6):
            a = math.radians(k * 60 + 30)
            px, py = cx + 34 * math.cos(a), cy + 34 * math.sin(a)
            d.rectangle([px - 4, py - 4, px + 4, py + 4], fill=rgba(accent, 240), outline=rgba(light, 220))
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=rgba(light, 250))
    elif kind == "serpent":
        # 天青牛蟒：盘旋蟒首 + 双角
        d.arc([10, 24, 118, 132], start=185, end=355, fill=rgba(color, 240), width=11)
        d.arc([22, 40, 106, 120], start=200, end=340, fill=rgba(light, 230), width=4)
        _poly(d, [(40, 50), (24, 16), (52, 40)], rgba(color, 245), rgba(light, 240), 2)
        _poly(d, [(88, 50), (104, 16), (76, 40)], rgba(color, 245), rgba(light, 240), 2)
        _poly(d, [(40, 52), (64, 30), (88, 52), (80, 84), (64, 96), (48, 84)], rgba(color, 230), rgba(light, 240), 2)
        d.ellipse([52, 54, 58, 60], fill=rgba(light, 255))
        d.ellipse([70, 54, 76, 60], fill=rgba(light, 255))
        d.line([(56, 78), (72, 78)], fill=rgba(accent, 255), width=2)
    elif kind == "icicle":
        # 冰碧帝皇蝎：冰晶簇
        for i, (bx, h, w) in enumerate([(64, 116, 20), (38, 78, 14), (90, 84, 15), (22, 52, 10), (106, 56, 11)]):
            _poly(d, [(bx, 122), (bx - w, 122), (bx, 122 - h), (bx + w, 122)], rgba(color, 220), rgba(light, 235), 2)
            d.line([(bx, 122 - h + 8), (bx, 114)], fill=rgba((255, 255, 255), 220), width=2)
        for k in range(6):
            _spark(d, 20 + k * 18, 20 + (k % 3) * 12, rgba(light, 220), 2)
    elif kind == "whirlpool":
        # 深海魔鲸王：漩涡水纹
        for k in range(5):
            r = 12 + k * 11
            d.arc([cx - r, cy - r, cx + r, cy + r], start=k * 70, end=k * 70 + 250, fill=rgba(mix(color, light, k / 5.0), 230), width=4)
        for k in range(3):
            a = k * 2.09
            d.arc([cx - 58, cy - 58, cx + 58, cy + 58], start=math.degrees(a), end=math.degrees(a) + 40, fill=rgba(light, 220), width=2)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=rgba(light, 250))
    elif kind == "foxtail":
        # 胡列娜：九尾狐尾扇
        for k in range(9):
            a = math.radians(-170 + k * 20)
            ex, ey = cx + 58 * math.cos(a), cy + 58 * math.sin(a)
            d.line([(cx, 108), (ex, ey)], fill=rgba(color, 230), width=7)
            d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=rgba(light, 235))
        d.ellipse([cx - 16, 84, cx + 16, 116], fill=rgba(color, 240), outline=rgba(light, 250))
    elif kind == "moonblade":
        # 邪月：新月刃
        d.pieslice([8, 8, 120, 120], start=40, end=320, fill=rgba(color, 235))
        d.ellipse([28, 20, 118, 112], fill=(0, 0, 0, 0))
        d.arc([20, 16, 112, 116], start=50, end=310, fill=rgba(light, 250), width=6)
        d.arc([44, 40, 108, 108], start=240, end=300, fill=rgba(light, 230), width=4)
        _spark(d, 98, 34, rgba(light, 230), 3)
    elif kind == "flame":
        # 焱：火焰领主纹章
        _poly(d, [(64, 6), (82, 40), (76, 56), (96, 44), (112, 86), (88, 116), (64, 122), (40, 116), (16, 86), (32, 44), (52, 56), (46, 40)],
              rgba(color, 235), rgba(light, 230), 2)
        _poly(d, [(64, 42), (78, 78), (64, 112), (50, 78)], rgba(light, 240))
        _poly(d, [(64, 62), (71, 84), (64, 102), (57, 84)], (255, 255, 255, 240))
    elif kind == "bonedragon":
        # 古榕：骨龙首
        _poly(d, [(24, 72), (40, 44), (72, 36), (98, 52), (112, 76), (92, 80), (70, 96), (52, 116), (44, 92), (28, 90)],
              rgba(color, 235), rgba(light, 245), 3)
        _poly(d, [(44, 46), (26, 12), (58, 34)], rgba(color, 245), rgba(light, 240), 2)
        _poly(d, [(74, 36), (88, 10), (94, 44)], rgba(color, 245), rgba(light, 240), 2)
        d.ellipse([62, 52, 74, 64], fill=rgba(accent, 255), outline=rgba(light, 255))
        d.ellipse([66, 55, 70, 59], fill=rgba(light, 255))
        for x in (56, 64, 72, 80):
            d.line([(x, 80), (x, 88)], fill=rgba(accent, 255), width=2)
    elif kind == "hammer":
        # 唐昊/唐三：昊天锤
        d.rectangle([56, 40, 72, 122], fill=rgba(accent, 245), outline=rgba(light, 230), width=2)
        d.rounded_rectangle([16, 8, 112, 56], radius=6, fill=rgba(color, 235), outline=rgba(light, 250), width=4)
        d.rectangle([24, 16, 104, 48], outline=rgba(accent, 220), width=2)
        for k in range(5):
            _spark(d, 30 + k * 17, 32, rgba(light, 240), 2)
        d.rectangle([50, 116, 78, 124], fill=rgba(color, 240), outline=rgba(light, 240), width=2)
    elif kind == "trident":
        # 波塞西：海神三叉戟
        d.rectangle([60, 34, 68, 124], fill=rgba(color, 245), outline=rgba(light, 230), width=2)
        d.line([(30, 12), (30, 62), (38, 78), (64, 78)], fill=rgba(light, 245), width=4)
        d.line([(98, 12), (98, 62), (90, 78), (64, 78)], fill=rgba(light, 245), width=4)
        d.line([(64, 4), (64, 78)], fill=(255, 255, 255, 240), width=5)
        _poly(d, [(30, 14), (22, 30), (38, 30)], rgba(color, 245))
        _poly(d, [(98, 14), (90, 30), (106, 30)], rgba(color, 245))
        _poly(d, [(64, 4), (56, 22), (72, 22)], rgba(color, 245))
        d.arc([36, 84, 92, 116], start=20, end=160, fill=rgba(accent, 240), width=3)
    elif kind == "asura":
        # 唐晨：修罗血目 + 血色裂斩
        d.ellipse([14, 40, 114, 92], fill=rgba(color, 225), outline=rgba(light, 245), width=4)
        d.ellipse([40, 46, 88, 86], fill=rgba((20, 4, 8), 255))
        d.ellipse([54, 56, 74, 76], fill=rgba(light, 255))
        d.ellipse([60, 62, 68, 70], fill=rgba(color, 255))
        for k in range(4):
            a = math.radians(k * 90 + 45)
            _poly(d, [(cx + 46 * math.cos(a), cy + 46 * math.sin(a)),
                      (cx + 62 * math.cos(a - 0.28), cy + 62 * math.sin(a - 0.28)),
                      (cx + 62 * math.cos(a + 0.28), cy + 62 * math.sin(a + 0.28))], rgba(color, 220), rgba(light, 230), 1)
    elif kind == "vine":
        # 唐三：蓝银皇藤蔓
        for k, off in enumerate((-20, 0, 20)):
            pts = []
            for i in range(14):
                t = i / 13.0
                x = 64 + off * 0.7 + math.sin(t * math.pi * 2 + k) * (22 if k != 1 else 14)
                y = 124 - t * 118
                pts.append((x, y))
            d.line(pts, fill=rgba(color, 240), width=5)
            for j in range(2, 14, 3):
                px, py = pts[j]
                d.ellipse([px - 6, py - 4, px + 6, py + 4], fill=rgba(light, 220), outline=rgba(color, 240))
        for k in range(5):
            _spark(d, 18 + k * 23, 26 + (k % 2) * 18, rgba(light, 220), 2)
    elif kind == "web":
        # 比比东：死亡蛛网
        spokes = 12
        for k in range(spokes):
            a = math.radians(k * 360.0 / spokes)
            d.line([(cx, cy), (cx + 62 * math.cos(a), cy + 62 * math.sin(a))], fill=rgba(color, 230), width=3)
        for r in (14, 28, 42, 56):
            pts = []
            for k in range(spokes + 1):
                a = math.radians(k * 360.0 / spokes)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            d.line(pts, fill=rgba(light, 215), width=2)
        for k in range(spokes):
            a = math.radians(k * 360.0 / spokes + 15)
            d.line([(cx + 28 * math.cos(a + 0.13), cy + 28 * math.sin(a + 0.13)), (cx + 42 * math.cos(a), cy + 42 * math.sin(a))],
                   fill=rgba(light, 190), width=2)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=rgba(light, 250))
    elif kind == "angel_sword":
        # 六翼天使：圣剑（剑尖朝下）
        _poly(d, [(64, 124), (50, 100), (50, 44), (78, 44), (78, 100)], rgba(color, 240), rgba(light, 255), 3)
        d.line([(64, 50), (64, 118)], fill=(255, 255, 255, 235), width=3)
        d.rectangle([34, 36, 94, 46], fill=rgba(light, 245), outline=rgba(accent, 240), width=2)
        d.rectangle([58, 8, 70, 38], fill=rgba(accent, 245), outline=rgba(light, 240), width=2)
        for side in (-1, 1):
            for k in range(3):
                x0 = 64 + side * 26
                pts = [(x0, 70), (x0 + side * (18 + k * 6), 46 + k * 10), (x0 + side * (6 + k * 3), 86 + k * 4)]
                _poly(d, pts, rgba(light, 215), rgba(color, 235), 1)
        _spark(d, 64, 22, rgba(light, 250), 4)
    elif kind == "angel_feather":
        # 六翼天使：金白羽毛
        pts_out = [(64, 120), (30, 76), (34, 40), (52, 14), (64, 4), (76, 14), (94, 40), (98, 76)]
        _poly(d, pts_out, rgba(color, 235), rgba(light, 255), 3)
        d.line([(64, 116), (64, 10)], fill=(255, 255, 255, 235), width=3)
        for k in range(5):
            y = 34 + k * 15
            w = 26 - k * 3
            d.line([(64, y), (64 - w, y + 9)], fill=rgba(light, 200), width=2)
            d.line([(64, y), (64 + w, y + 9)], fill=rgba(light, 200), width=2)
    glow(im, layer, radius=5, strength=1.35)
    return im


# ---------------------------------------------------------------- 模型
def plane_model(tex_name, orientation="xy"):
    uv = [0, 0, 16, 16]
    if orientation == "xy":
        el = {"from": [0, 0, 7.9], "to": [16, 16, 8.1],
              "faces": {"north": {"uv": uv, "texture": "#0"}, "south": {"uv": uv, "texture": "#0"}}}
    else:
        el = {"from": [0, 7.9, 0], "to": [16, 8.1, 16],
              "faces": {"up": {"uv": uv, "texture": "#0"}, "down": {"uv": uv, "texture": "#0"}}}
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"}, "elements": [el]}


def cross_model(tex_name):
    els = [
        {"from": [0, 0, 7.85], "to": [16, 16, 8.15],
         "faces": {"north": {"uv": [0, 0, 16, 16], "texture": "#0"}, "south": {"uv": [0, 0, 16, 16], "texture": "#0"}}},
        {"from": [7.85, 0, 0], "to": [8.15, 16, 16],
         "faces": {"west": {"uv": [0, 0, 16, 16], "texture": "#0"}, "east": {"uv": [0, 0, 16, 16], "texture": "#0"}}},
    ]
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"}, "elements": els}


def beam_model(tex_name):
    faces = {f: {"uv": [0, 0, 16, 16], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"},
            "elements": [{"from": [5.5, 5.5, 0], "to": [10.5, 10.5, 16], "faces": faces}]}


def orb_model(tex_name):
    els = [
        {"from": [6.0, 6.0, 6.0], "to": [10.0, 10.0, 10.0],
         "faces": {f: {"uv": [0, 0, 16, 16], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
        {"from": [1.5, 7.2, 7.2], "to": [14.5, 8.8, 8.8], "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45},
         "faces": {f: {"uv": [0, 4, 16, 12], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
        {"from": [7.2, 1.5, 7.2], "to": [8.8, 14.5, 8.8], "rotation": {"origin": [8, 8, 8], "axis": "z", "angle": 45},
         "faces": {f: {"uv": [4, 0, 12, 16], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
        {"from": [7.2, 7.2, 1.5], "to": [8.8, 8.8, 14.5], "rotation": {"origin": [8, 8, 8], "axis": "x", "angle": 45},
         "faces": {f: {"uv": [2, 2, 14, 14], "texture": "#0"} for f in ("north", "south", "east", "west", "up", "down")}},
    ]
    return {"textures": {"0": f"douluo:item/{tex_name}", "particle": f"douluo:item/{tex_name}"}, "elements": els}


def _tex_func(shape):
    return {
        "circle": tex_circle,
        "ring": tex_ring,
        "slash": tex_slash,
        "orb": tex_orb,
        "beam": tex_beam,
        "pillar": tex_pillar,
        "spike": tex_spike,
        "wave": tex_wave,
    }[shape]


def _model_for(shape, tex_name):
    if shape == "circle" or shape == "ring":
        return plane_model(tex_name, "xz")
    if shape in ("slash", "pillar", "wave"):
        return plane_model(tex_name, "xy")
    if shape in ("spike",):
        return cross_model(tex_name)
    if shape == "orb":
        return orb_model(tex_name)
    if shape == "beam":
        return beam_model(tex_name)
    return plane_model(tex_name, "xy")


class BossFxIndex:
    """给 Java 端/文档对照：key -> 同名模型前缀（bfx_<code>_<shape>）。"""
    pass


def model_name(code, shape):
    return f"bfx_{code}_{shape}"


def cmd_for(idx, shape_idx):
    return CBASE + idx * 10 + shape_idx


def build_all():
    os.makedirs(TEX_DIR, exist_ok=True)
    os.makedirs(MODEL_DIR, exist_ok=True)
    overrides_path = os.path.join(PACK_ROOT, "assets", "minecraft", "models", "item", "amethyst_shard.json")
    with open(overrides_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    existing = {o["predicate"]["custom_model_data"] for o in data["overrides"]}
    added = 0
    manifest = {}
    for idx, (key, code, color, light, accent, special) in enumerate(BOSS_FX_DEFS):
        manifest[key] = {"code": code, "base": cmd_for(idx, 0)}
        for s_idx, shape in enumerate(SHAPES):
            tex = _tex_func(shape)(color, light, accent)
            mn = model_name(code, shape)
            tex.save(os.path.join(TEX_DIR, mn + ".png"))
            model = _model_for(shape, mn)
            with open(os.path.join(MODEL_DIR, mn + ".json"), "w", encoding="utf-8") as f:
                json.dump(model, f, ensure_ascii=False, separators=(",", ":"))
            cmd = cmd_for(idx, s_idx)
            if cmd not in existing:
                data["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{mn}"})
                existing.add(cmd)
                added += 1
        # 专属象形
        mn = model_name(code, "special")
        tex_special(special, color, light, accent).save(os.path.join(TEX_DIR, mn + ".png"))
        model = plane_model(mn, "xz") if special in ("fissure", "whirlpool", "web") else plane_model(mn, "xy")
        with open(os.path.join(MODEL_DIR, mn + ".json"), "w", encoding="utf-8") as f:
            json.dump(model, f, ensure_ascii=False, separators=(",", ":"))
        cmd = cmd_for(idx, 8)
        if cmd not in existing:
            data["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{mn}"})
            existing.add(cmd)
            added += 1
    # w6 天使专属 5750 / 5751
    for i, (shape, color, light, accent) in enumerate(W6_EXTRA):
        mn = f"bfx_{shape}"
        tex_special(shape, color, light, accent).save(os.path.join(TEX_DIR, mn + ".png"))
        model = plane_model(mn, "xy")
        with open(os.path.join(MODEL_DIR, mn + ".json"), "w", encoding="utf-8") as f:
            json.dump(model, f, ensure_ascii=False, separators=(",", ":"))
        cmd = 5750 + i
        if cmd not in existing:
            data["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{mn}"})
            existing.add(cmd)
            added += 1
    # 1.20.1 覆盖匹配是「阈值<=CMD 且 JSON 靠后者优先」，必须升序排列，避免高编号错渲染成靠后的低编号模型
    data["overrides"].sort(key=lambda o: o["predicate"]["custom_model_data"])
    with open(overrides_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print("boss fx models:", len(BOSS_FX_DEFS) * 9 + len(W6_EXTRA), "new overrides:", added,
          "total overrides:", len(data["overrides"]))
    return manifest


MANIFEST = {}

if __name__ == "__main__":
    MANIFEST = build_all()
    print(json.dumps(MANIFEST, ensure_ascii=False, indent=1))