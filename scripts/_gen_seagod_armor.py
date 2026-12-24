# -*- coding: utf-8 -*-
"""V1.3.3 第三批：生成海神神装（seagod）盔甲穿戴贴图与物品图标。
原版下界合金甲型重着色为深海青蓝 + 鎏金边 + 海神三叉戟纹章，保留原版盔甲 UV 形状。"""
from pathlib import Path
from PIL import Image

ROOT = Path(r"D:\Users\32088\桌面\mc")
SRC = ROOT / "work_gameplay" / "scripts" / "_seagod_armor"
RP = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"

# 深海青蓝 9 阶（暗 -> 亮）
SEA = [
    (7, 31, 44, 255),      # 0 最深描边
    (11, 49, 66, 255),
    (16, 69, 87, 255),
    (20, 90, 112, 255),
    (26, 114, 138, 255),
    (35, 142, 166, 255),
    (60, 182, 203, 255),
    (111, 217, 234, 255),
    (185, 244, 255, 255),  # 8 最亮水光
]
GOLD_D = (122, 86, 28, 255)
GOLD = (201, 158, 58, 255)
GOLD_L = (255, 224, 130, 255)
PEARL = (236, 252, 255, 255)
CYAN = (164, 244, 255, 255)

# 原版 9 个亮度等级（按 sum(rgb) 排序，索引 0 最暗 -> 8 最亮）
SRC_LUMS = [30, 51, 57, 99, 128, 143, 170, 215, 268, 340]


def rank_map(im):
    cols = sorted({p[:3] for p in im.getdata() if p[3] > 0}, key=lambda c: sum(c))
    return {c: i * (len(SEA) - 1) // max(1, len(cols) - 1) for i, c in enumerate(cols)}


def recolor(im):
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    rmap = rank_map(im)
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] == 0:
                continue
            out.putpixel((x, y), SEA[rmap[p[:3]]])
    return out


def paint(im, cells):
    for (x, y), col in cells:
        if 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3] > 0:
            im.putpixel((x, y), col)


def gold_band_row(im, y, x0, x1, diamond=None):
    cells = []
    for x in range(x0, x1 + 1):
        if (x - x0) in (0, x1 - x0):
            c = GOLD_D
        elif (x - x0) % 4 == 0:
            c = GOLD_L
        else:
            c = GOLD
        cells.append(((x, y), c))
    if diamond:
        dx = diamond
        cells = [((x, y), (CYAN if x in (dx, dx + 1) else c)) for (x, _y), c in cells]
    paint(im, cells)


def make_layer1():
    im = recolor(Image.open(SRC / "netherite_layer_1.png").convert("RGBA"))
    # 头盔顶部纵向金冠脊
    for y in range(1, 9):
        paint(im, [((11, y), GOLD_L if y % 2 else GOLD), ((12, y), GOLD)])
    # 头盔额环（环绕整顶头盔的金箍）+ 正面海蓝宝石
    gold_band_row(im, 9, 0, 31)
    paint(im, [((10, 8), GOLD), ((11, 8), CYAN), ((12, 8), PEARL), ((13, 8), GOLD),
               ((11, 9), CYAN), ((12, 9), PEARL)])
    # 胸甲正面：海神三叉戟纹章（x20..27 / y23..29）
    trident = [
        ((22, 23), GOLD_L), ((25, 23), GOLD_L),
        ((21, 24), GOLD_L), ((22, 24), GOLD), ((23, 24), GOLD), ((24, 24), GOLD), ((25, 24), GOLD), ((26, 24), GOLD_L),
        ((21, 25), GOLD), ((22, 25), GOLD), ((25, 25), GOLD), ((26, 25), GOLD),
        ((23, 25), CYAN), ((24, 25), PEARL),
        ((23, 26), GOLD), ((24, 26), GOLD),
        ((23, 27), GOLD_L), ((24, 27), GOLD_L),
        ((22, 28), GOLD), ((23, 28), GOLD), ((24, 28), GOLD), ((25, 28), GOLD),
        ((23, 29), GOLD_L), ((24, 29), GOLD_L),
    ]
    paint(im, trident)
    # 胸甲肩甲金边（左右肩顶小块）
    paint(im, [((45, 17), GOLD), ((46, 17), GOLD), ((45, 18), GOLD_L), ((46, 18), GOLD),
               ((9, 17), GOLD), ((10, 17), GOLD), ((9, 18), GOLD_L), ((10, 18), GOLD)])
    return im


def make_layer2():
    im = recolor(Image.open(SRC / "netherite_layer_2.png").convert("RGBA"))
    # 腰带金环 + 海蓝宝石扣
    gold_band_row(im, 20, 0, 15, diamond=7)
    paint(im, [((7, 20), CYAN), ((8, 20), PEARL)])
    # 裤脚金线
    paint(im, [((x, 27), GOLD) for x in list(range(0, 16)) + list(range(16, 24)) + list(range(26, 32))])
    return im


def make_icon(name, kind):
    im = recolor(Image.open(SRC / f"netherite_{name}.png").convert("RGBA"))
    if kind == "helmet":
        # 顶饰金脊 + 眉甲金箍 + 海蓝宝石
        paint(im, [((7, 3), GOLD_L), ((8, 3), GOLD), ((7, 4), GOLD), ((8, 4), GOLD_L),
                   ((7, 5), GOLD_L), ((8, 5), GOLD), ((7, 6), GOLD), ((8, 6), GOLD_L)])
        for x in range(4, 12):
            paint(im, [((x, 7), GOLD_L if x in (5, 10) else (GOLD_D if x in (4, 11) else GOLD))])
        paint(im, [((7, 8), CYAN), ((8, 8), PEARL)])
    elif kind == "chestplate":
        # 胸口三叉戟小徽记 + 肩部金边
        paint(im, [((6, 3), GOLD), ((9, 3), GOLD), ((3, 4), GOLD_D), ((4, 4), GOLD),
                   ((11, 4), GOLD), ((12, 4), GOLD_D),
                   ((7, 8), CYAN), ((8, 8), PEARL),
                   ((6, 9), GOLD_L), ((7, 9), GOLD), ((8, 9), GOLD), ((9, 9), GOLD_L),
                   ((6, 10), GOLD), ((9, 10), GOLD),
                   ((7, 11), GOLD_L), ((8, 11), GOLD_L),
                   ((7, 12), GOLD), ((8, 12), GOLD)])
    elif kind == "leggings":
        # 腰带金线 + 宝石扣
        gold_band_row(im, 3, 4, 11, diamond=7)
        paint(im, [((7, 3), CYAN), ((8, 3), PEARL), ((4, 12), GOLD_D), ((11, 12), GOLD_D),
                   ((5, 12), GOLD), ((10, 12), GOLD)])
    elif kind == "boots":
        # 靴口金边
        paint(im, [((4, 5), GOLD_L), ((5, 5), GOLD), ((10, 5), GOLD_L), ((11, 5), GOLD),
                   ((4, 4), GOLD), ((5, 4), GOLD_D), ((10, 4), GOLD), ((11, 4), GOLD_D)])
    return im


def main():
    layer1 = make_layer1()
    layer2 = make_layer2()
    armor_dir = RP / "assets" / "minecraft" / "textures" / "models" / "armor"
    armor_dir.mkdir(parents=True, exist_ok=True)
    layer1.save(armor_dir / "seagod_layer_1.png")
    layer2.save(armor_dir / "seagod_layer_2.png")

    tex_dir = RP / "assets" / "douluo" / "textures" / "item"
    mod_dir = RP / "assets" / "douluo" / "models" / "item"
    tex_dir.mkdir(parents=True, exist_ok=True)
    mod_dir.mkdir(parents=True, exist_ok=True)
    for kind in ["helmet", "chestplate", "leggings", "boots"]:
        make_icon(kind, kind).save(tex_dir / f"seagod_{kind}.png")
        (mod_dir / f"seagod_{kind}.json").write_text(
            '{\n  "parent": "minecraft:item/generated",\n  "textures": {\n'
            f'    "layer0": "douluo:item/seagod_{kind}"\n  }}\n', encoding="utf-8")

    # 预览拼图（放大 6 倍 + 黑底），方便人工验收
    prev = Image.new("RGBA", (64 * 6, (32 * 2 + 12) * 6), (28, 30, 38, 255))
    for i, lay in enumerate([layer1, layer2]):
        bg = Image.new("RGBA", lay.size, (28, 30, 38, 255))
        bg.alpha_composite(lay)
        prev.alpha_composite(bg.resize((64 * 6, 32 * 6), Image.NEAREST), (0, i * 32 * 6))
    prev.save(SRC / "seagod_layers_preview.png")
    icons = Image.new("RGBA", (16 * 8 * 4 + 30, 16 * 8), (28, 30, 38, 255))
    for i, kind in enumerate(["helmet", "chestplate", "leggings", "boots"]):
        ic = make_icon(kind, kind).resize((128, 128), Image.NEAREST)
        icons.alpha_composite(ic, (i * 138, 0))
    icons.save(SRC / "seagod_icons_preview.png")
    print("seagod armor textures generated")


if __name__ == "__main__":
    main()