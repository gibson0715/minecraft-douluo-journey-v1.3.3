# -*- coding: utf-8 -*-
"""
生成《渐渐的斗罗之旅》主菜单主题资源包 Douluo_Title.zip：
  - panorama_overlay.png : 用户选定的「落日对决」背景图（1920x1080，带轻微暗角/按钮区压暗，保证菜单可读）
  - minecraft.png        : 定制标题字「渐渐的斗罗之旅」（1024x256，Top 176px 生效，对应原版 256x44 绘制区域）
  - edition.png          : 全透明（去掉 EXCALIBUR / JAVA EDITION 副标题残留）
  - splashes.txt         : 斗罗大陆主题闪烁标语（替换 EXCALIBUR 的 Prepare for battle!）
  - pack.mcmeta / pack.png
同时生成 1920x1080 主界面效果预览图（非交付物，仅内部 QA）。
"""
from pathlib import Path
import zipfile, io, json, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

ROOT = Path(r"D:\Users\32088\桌面\mc")
TITLE_DIR = ROOT / "work_gameplay" / "resourcepack" / "title"
SRC_IMG = TITLE_DIR / "canvas_selected.jpg"
OUT_ZIP = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Title.zip"
PREVIEW = TITLE_DIR / "preview_title_1080p.jpg"
LOGO_PREVIEW = TITLE_DIR / "logo_preview.png"

TITLE_TEXT = "渐渐的斗罗之旅"
FONT_PATH = r"C:\Windows\Fonts\STXINGKA.TTF"

SPLASHES = [
    "斗罗大陆，武魂觉醒！",
    "蓝银皇，缠绕！",
    "昊天锤，乱披风！",
    "猎杀魂兽，吸收魂环！",
    "十万年魂环，等你来拿！",
    "七宝琉璃塔，天下第一辅助！",
    "史莱克七怪，从不分开！",
    "海神岛，欢迎你！",
    "唐三，你的蓝银草开花了！",
    "封号斗罗，不过如此！",
    "唐门暗器，例不虚发！",
    "凤凰啸天击！",
    "白虎金刚变！",
    "蓝电霸王龙，雷霆万钧！",
    "一步步走向封号斗罗！",
    "渐渐的斗罗之旅！",
    " Prepare for Douluo! ",
    "圣魂村少年，起航！",
    "星斗大森林，魂兽横行！",
    "吸收魂环，越级挑战！",
]


def build_background():
    """裁剪/缩放为 1920x1080，并烘焙轻微暗角+按钮区压暗+顶部压暗。"""
    im = Image.open(SRC_IMG).convert("RGB")
    # 2730x1536 -> 1920x1080（同为 16:9）
    bg = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    bg = ImageEnhance.Contrast(bg).enhance(1.03)
    bg = ImageEnhance.Color(bg).enhance(1.04)

    w, h = bg.size
    # 1) 全屏暗角
    vig = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vig)
    # 径向渐变：用多层椭圆叠加近似
    for i in range(12):
        t = i / 11.0
        bbox = [int(-w * 0.15 + w * 0.08 * t), int(-h * 0.15 + h * 0.08 * t),
                int(w * 1.15 - w * 0.08 * t), int(h * 1.15 - h * 0.08 * t)]
        vd.ellipse(bbox, fill=int(120 * (1 - t)))
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    # 中心保持明亮：反过来即边缘暗
    black = Image.new("RGB", (w, h), (0, 0, 0))
    bg = Image.composite(black, bg, vig.point(lambda v: int(v * 0.55)))

    # 2) 中央按钮区域轻微压暗（竖向柔边带）
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    bw, bh = 760, 700
    bx, by = (w - bw) // 2, 350
    od.rounded_rectangle([bx, by, bx + bw, by + bh], radius=160, fill=(6, 4, 12, 92))
    overlay = overlay.filter(ImageFilter.GaussianBlur(110))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")

    # 3) 顶部压暗，给标题字留出对比
    top = Image.new("L", (1, h), 0)
    for y in range(h):
        a = max(0.0, 1.0 - y / (h * 0.34))
        val = int(255 * (a ** 1.7) * 0.50)
        top.putpixel((0, y), val)
    top = top.resize((w, h))
    black2 = Image.new("RGB", (w, h), (4, 2, 8))
    bg = Image.composite(black2, bg, top)

    # 4) 四角微暗角收边
    edge = Image.new("L", (w, h), 0)
    ed = ImageDraw.Draw(edge)
    for i in range(8):
        t = i / 7.0
        ed.rounded_rectangle(
            [int(w * 0.04 * (1 - t)), int(h * 0.04 * (1 - t)), int(w - w * 0.04 * (1 - t)), int(h - h * 0.04 * (1 - t))],
            radius=160, outline=int(26 * (1 - t) + 8))
    edge = edge.filter(ImageFilter.GaussianBlur(80))
    bg = Image.composite(black2, bg, edge.point(lambda v: min(255, int(v * 0.9))))
    return bg


def fit_font(draw, text, font_path, start_size, max_width, stroke):
    size = start_size
    while size > 60:
        font = ImageFont.truetype(font_path, size)
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke)
        if bbox[2] - bbox[0] <= max_width:
            return font, bbox
        size -= 4
    font = ImageFont.truetype(font_path, size)
    return font, draw.textbbox((0, 0), text, font=font, stroke_width=stroke)


def build_logo():
    """生成 1024x256 标题贴图；原版 LogoDrawer 只读取顶部 256x44/256x64 区域（即顶部 176px）。"""
    S = 2  # 2x 超采样
    CW, CH = 1024 * S, 176 * S          # 内容区 2048x352
    full = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))

    probe = ImageDraw.Draw(full)
    stroke_w = 16
    font, bbox = fit_font(probe, TITLE_TEXT, FONT_PATH, 280, int(CW * 0.90), stroke_w)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    # 居中（略微上移，给 3D 立体厚度留底部空间）
    ox = (CW - tw) // 2 - bbox[0]
    oy = (CH - th) // 2 - bbox[1] - 10

    def draw_text_layer(fill_color, stroke_color=None, sw=0, dx=0, dy=0):
        layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.text((ox + dx, oy + dy), TITLE_TEXT, font=font, fill=fill_color,
               stroke_width=sw, stroke_fill=stroke_color if stroke_color else fill_color)
        return layer

    # ---- 1) 外发光（金色光晕） ----
    glow_mask = draw_text_layer((255, 190, 70, 255), (255, 190, 70, 255), sw=stroke_w + 6).split()[3]
    glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gold_glow = Image.new("RGBA", (CW, CH), (255, 150, 36, 255))
    glow = Image.composite(gold_glow, glow, glow_mask)
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    # 放大光晕不透明度
    a = glow.split()[3].point(lambda v: min(255, int(v * 1.35)))
    glow.putalpha(a)
    full = Image.alpha_composite(full, glow)

    # ---- 2) 3D 立体厚度（向右下挤出） ----
    for i in range(22, 0, -1):
        t = i / 22.0
        # 越靠底部越暗：深棕红 -> 近黑
        col = (int(92 - 58 * t), int(38 - 24 * t), int(12 - 8 * t), 255)
        layer = draw_text_layer(col, col, sw=stroke_w, dx=int(i * 0.9), dy=int(i * 0.72))
        full = Image.alpha_composite(full, layer)

    # ---- 3) 深色厚描边 ----
    outline = draw_text_layer((36, 15, 5, 255), (24, 9, 3, 255), sw=stroke_w + 4)
    full = Image.alpha_composite(full, outline)

    # ---- 4) 金色渐变字面（裁剪到字形 + 描边区） ----
    # 渐变：顶白金光 -> 亮金 -> 橙金 -> 暗金
    grad = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y_top = max(0, oy + bbox[1] - 10)
    y_bot = min(CH, oy + bbox[3] + 10)
    stops = [
        (0.00, (255, 252, 232)),
        (0.18, (255, 238, 170)),
        (0.42, (255, 205, 86)),
        (0.68, (238, 156, 40)),
        (0.86, (184, 104, 22)),
        (1.00, (116, 58, 10)),
    ]
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, (y_bot - y_top))
        for k in range(len(stops) - 1):
            t0, c0 = stops[k]
            t1, c1 = stops[k + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                col = tuple(int(c0[j] + (c1[j] - c0[j]) * u) for j in range(3)) + (255,)
                gd.line([(0, y), (CW, y)], fill=col)
                break
    face_mask = draw_text_layer((255, 255, 255, 255), (255, 255, 255, 255), sw=stroke_w - 3).split()[3]
    face = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    face = Image.composite(grad, face, face_mask)
    # 字面内高光：上缘偏移蒙版提亮
    hi_mask = ImageChops.subtract(face_mask, ImageChops.offset(face_mask, 0, 7))
    hi = Image.new("RGBA", (CW, CH), (255, 255, 240, 0))
    hi.putalpha(hi_mask.point(lambda v: int(v * 0.62)))
    face = Image.alpha_composite(face, hi)
    full = Image.alpha_composite(full, face)

    # ---- 5) 内描金边（细亮边提升层次） ----
    rim_mask = draw_text_layer((255, 240, 190, 255), (255, 240, 190, 255), sw=stroke_w - 8).split()[3]
    inner_dark = draw_text_layer((120, 62, 12, 255), (120, 62, 12, 255), sw=stroke_w - 12).split()[3]
    inner_rim = ImageChops.subtract(rim_mask, inner_dark)
    rim = Image.new("RGBA", (CW, CH), (255, 232, 160, 0))
    rim.putalpha(inner_rim.point(lambda v: int(v * 0.50)))
    full = Image.alpha_composite(full, rim)

    # ---- 6) 点缀：两侧菱形金饰 + 少量星屑 ----
    deco = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    cy = int(CH * 0.47)
    # 左右对称的细金线与菱形
    left_x0, left_x1 = 24, 60
    right_x1, right_x0 = CW - 24, CW - 60
    for (x0, x1) in ((left_x0, left_x1), (right_x0, right_x1)):
        dd.line([(x0, cy), (x1, cy)], fill=(255, 214, 120, 190), width=4)
    for cx in (left_x0 + 6, right_x1 - 6):
        r = 11
        dd.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(255, 226, 150, 220))
    # 星屑
    rnd = random.Random(20261222)
    for _ in range(26):
        sx = rnd.randint(50, CW - 50)
        sy = rnd.randint(30, CH - 50)
        if ox < sx < ox + tw and oy < sy < oy + th:
            continue
        r = rnd.choice([2, 2, 3, 4])
        alpha = rnd.randint(110, 220)
        dd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 232, 170, alpha))
    deco = deco.filter(ImageFilter.GaussianBlur(0.8))
    full = Image.alpha_composite(full, deco)

    # 缩小到 1024x176 并放入 1024x256 顶部
    content = full.resize((1024, 176), Image.Resampling.LANCZOS)
    logo = Image.new("RGBA", (1024, 256), (0, 0, 0, 0))
    logo.paste(content, (0, 0), content)
    return logo


def build_pack_icon(bg):
    """pack.png：256x256 中心裁切，叠加金框与「斗罗」印章。"""
    w, h = bg.size
    side = h
    left = (w - side) // 2
    crop = bg.crop((left, 0, left + side, side)).resize((256, 256), Image.Resampling.LANCZOS).convert("RGBA")
    # 暗角 + 金色描边
    d = ImageDraw.Draw(crop, "RGBA")
    for i in range(10):
        d.rounded_rectangle([i, i, 255 - i, 255 - i], radius=26 - i, outline=(255, 204, 102, int(240 - i * 20)), width=1)
    # 中央书法「斗」
    font = ImageFont.truetype(FONT_PATH, 150)
    txt = "斗"
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=8)
    tx = (256 - (bb[2] - bb[0])) // 2 - bb[0]
    ty = (256 - (bb[3] - bb[1])) // 2 - bb[1]
    d.text((tx + 4, ty + 5), txt, font=font, fill=(40, 16, 4, 190), stroke_width=8, stroke_fill=(40, 16, 4, 190))
    d.text((tx, ty), txt, font=font, fill=(255, 220, 120, 255), stroke_width=6, stroke_fill=(90, 40, 8, 255))
    return crop


def build_preview(bg, logo):
    """生成 1920x1080 简化主菜单预览（GUI scale 3，640x360 逻辑坐标）。"""
    W, H = 1920, 1080
    canvas = bg.copy().convert("RGBA")
    # 标题字：逻辑 x=320-128=192, y=30, 256x44 -> 物理 (576,90,768,132)
    lg = logo.crop((0, 0, 1024, 176)).resize((768, 132), Image.Resampling.LANCZOS)
    canvas.alpha_composite(lg, (576, 90))
    # 闪烁标语（旋转 -20°，黄色带阴影）
    splash_text = "蓝银皇，缠绕！"
    # 估算渲染宽度换算到物理像素：逻辑高度 ~ 1.8*9=16px -> 物理 48px，字体约 40
    sf = ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", 40)
    tmp = Image.new("RGBA", (900, 160), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.text((10, 10), splash_text, font=sf, fill=(255, 255, 40, 255), stroke_width=4, stroke_fill=(60, 46, 0, 255))
    tmp = tmp.rotate(20, expand=True, resample=Image.Resampling.BICUBIC)
    # 大致放在标题右侧外缘
    canvas.alpha_composite(tmp, (1150, 150))
    # 模拟 Excalibur 风格棕木按钮（逻辑宽 200，高 20，间距 24；首按钮 y=138）
    d = ImageDraw.Draw(canvas, "RGBA")
    labels = ["单人游戏", "多人游戏", "Minecraft Realms", "模组"]
    x0, bw, bh, gap = 660, 600, 60, 12   # 逻辑 20px 高 -> 60px，间距 24→72（这里用 72）
    y0 = 414
    for idx, lab in enumerate(labels):
        y = y0 + idx * 72
        d.rectangle([x0 + 4, y + 4, x0 + bw + 4, y + bh + 4], fill=(0, 0, 0, 110))
        d.rectangle([x0, y, x0 + bw, y + bh], fill=(52, 38, 28, 235), outline=(150, 128, 96, 255), width=3)
        d.rectangle([x0 + 3, y + 3, x0 + bw - 3, y + bh - 3], outline=(25, 18, 13, 255), width=2)
        f = ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", 26)
        bb = d.textbbox((0, 0), lab, font=f)
        d.text((x0 + (bw - (bb[2] - bb[0])) // 2, y + (bh - (bb[3] - bb[1])) // 2 - bb[1]), lab, font=f, fill=(240, 240, 240, 255))
    # 底部两小按钮（选项 / 退出游戏）
    for idx, lab in enumerate(["选项...", "退出游戏"]):
        x = 660 + idx * 312
        y = y0 + 4 * 72 + 12
        d.rectangle([x, y, x + 288, y + 60], fill=(52, 38, 28, 235), outline=(150, 128, 96, 255), width=3)
        f = ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", 26)
        bb = d.textbbox((0, 0), lab, font=f)
        d.text((x + (288 - (bb[2] - bb[0])) // 2, y + (60 - (bb[3] - bb[1])) // 2 - bb[1]), lab, font=f, fill=(240, 240, 240, 255))
    canvas.convert("RGB").save(PREVIEW, quality=93)


def main():
    TITLE_DIR.mkdir(parents=True, exist_ok=True)
    bg = build_background()
    logo = build_logo()
    logo.save(LOGO_PREVIEW)
    ed = Image.new("RGBA", (128, 16), (0, 0, 0, 0))
    packpng = build_pack_icon(bg)

    pack_meta = {
        "pack": {
            "pack_format": 15,
            "description": "§6渐渐的斗罗之旅 §7· §e斗罗大陆主题主界面\n§8落日森林 · 昊天之锤与蓝银皇"
        }
    }

    buf_bg = io.BytesIO(); bg.save(buf_bg, "PNG", optimize=True)
    buf_logo = io.BytesIO(); logo.save(buf_logo, "PNG", optimize=True)
    buf_ed = io.BytesIO(); ed.save(buf_ed, "PNG", optimize=True)
    buf_pp = io.BytesIO(); packpng.save(buf_pp, "PNG", optimize=True)

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("pack.mcmeta", json.dumps(pack_meta, ensure_ascii=False, indent=2))
        z.writestr("pack.png", buf_pp.getvalue())
        z.writestr("assets/minecraft/textures/gui/title/background/panorama_overlay.png", buf_bg.getvalue())
        z.writestr("assets/minecraft/textures/gui/title/minecraft.png", buf_logo.getvalue())
        z.writestr("assets/minecraft/textures/gui/title/edition.png", buf_ed.getvalue())
        z.writestr("assets/minecraft/texts/splashes.txt", "\n".join(SPLASHES) + "\n")

    build_preview(bg, logo)
    bg.save(TITLE_DIR / "panorama_overlay_1920x1080.png", optimize=True)
    logo.save(TITLE_DIR / "minecraft_1024x256.png", optimize=True)
    print("ZIP:", OUT_ZIP, OUT_ZIP.stat().st_size, "bytes")
    print("BG PNG bytes:", len(buf_bg.getvalue()))
    print("LOGO PNG bytes:", len(buf_logo.getvalue()))
    print("PREVIEW:", PREVIEW)


if __name__ == "__main__":
    main()