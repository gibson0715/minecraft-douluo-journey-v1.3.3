"""V1.4.0 神域（douluo:god_realm）建筑生成器。

生成 datapack 函数 god/build_realm.mcfunction：五座神考殿 + 中央神界中枢。
坐标为方块坐标；平台顶面 y=-21，人物行走 y=-20。所有方块仅使用原版 1.20.1 方块。
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "datapack/douluo_gameplay/data/douluo/functions/gameplay/god/build_realm.mcfunction"

Y = -21  # solid floor top
W = -20  # walking level

SITES = {
    "asura": (-48, -16),
    "angel": (48, -16),
    "rakshasa": (-30, 42),
    "food": (30, 42),
    "jiucai": (0, -58),
}

cmds: list[str] = []


def fill(x1, y1, z1, x2, y2, z2, block):
    x1, x2 = min(x1, x2), max(x1, x2)
    y1, y2 = min(y1, y2), max(y1, y2)
    z1, z2 = min(z1, z2), max(z1, z2)
    if (x1, y1, z1) == (x2, y2, z2):
        cmds.append(f"setblock {x1} {y1} {z1} {block}")
    else:
        cmds.append(f"fill {x1} {y1} {z1} {x2} {y2} {z2} {block}")


def setb(x, y, z, block):
    fill(x, y, z, x, y, z, block)


def disc(cx: int, cz: int, r: float, block: str, y: int = Y):
    """约 1 格精度的实心圆盘，按行 fill。"""
    ir = int(math.floor(r))
    for dz in range(-ir, ir + 1):
        half = math.floor(math.sqrt(max(0.0, r * r - dz * dz)) + 0.25)
        fill(cx - half, y, cz + dz, cx + half, y, cz + dz, block)


def ring(cx: int, cz: int, r_out: float, r_in: float, block: str, y: int = Y):
    ir = int(math.floor(r_out))
    for dz in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            d2 = dx * dx + dz * dz
            if r_in * r_in <= d2 <= r_out * r_out:
                setb(cx + dx, y, cz + dz, block)


def marker(x: float, y: float, z: float, tag: str):
    cmds.append(
        f'summon minecraft:marker {x} {y} {z} {{Tags:["dl_god_decor","{tag}"]}}'
    )


def label(x: float, y: float, z: float, title: str, sub: str, color: str):
    text = (
        '{"text":"' + title + '","color":"' + color + '","bold":true,"extra":['
        '{"text":"\\\\n' + sub + '","color":"white","bold":false}]}'
    )
    cmds.append(
        f'summon minecraft:text_display {x} {y} {z} '
        '{Tags:["dl_god_decor","dl_god_label"],billboard:"center",alignment:"center",'
        'default_background:0b,background:0,shadow:1b,see_through:0b,view_range:128.0f,'
        "text:'" + text + "'}"
    )


def pillar(cx: int, cz: int, base: str, cap: str, height: int = 6, light: str | None = None):
    fill(cx, W, cz, cx, W + height - 1, cz, base)
    setb(cx, W + height, cz, cap)
    if light:
        setb(cx, W + height + 1, cz, light)


def ring_pillars(cx: int, cz: int, r: float, count: int, base: str, cap: str,
                 height: int = 6, light: str | None = "minecraft:sea_lantern", phase: float = 0.0):
    for i in range(count):
        a = phase + (math.tau * i / count)
        pillar(round(cx + math.cos(a) * r), round(cz + math.sin(a) * r), base, cap, height, light)


# ------------------------------------------------------------------
# 中央神界中枢：五方神碑 + 环形地纹 + 星桥（装饰）
# ------------------------------------------------------------------
def build_hub():
    cx, cz = 0, 0
    disc(cx, cz, 14.2, "minecraft:calcite")
    disc(cx, cz, 11.8, "minecraft:smooth_quartz")
    disc(cx, cz, 7.6, "minecraft:chiseled_quartz_block")
    disc(cx, cz, 3.2, "minecraft:gold_block")
    ring(cx, cz, 12.3, 11.6, "minecraft:gold_block")
    for dx, dz, block in [(-9, 0, "minecraft:quartz_pillar[axis=y]"), (9, 0, "minecraft:quartz_pillar[axis=y]"),
                          (0, -9, "minecraft:quartz_pillar[axis=y]"), (0, 9, "minecraft:quartz_pillar[axis=y]")]:
        setb(cx + dx, W, cz + dz, block)
        setb(cx + dx, W + 1, cz + dz, "minecraft:sea_lantern")
    # 五方神碑：配色对应五神
    obelisks = [
        (-28, -9, "minecraft:polished_blackstone_bricks", "minecraft:redstone_block"),
        (28, -9, "minecraft:quartz_pillar[axis=y]", "minecraft:gold_block"),
        (-17, 26, "minecraft:gilded_blackstone", "minecraft:amethyst_block"),
        (17, 26, "minecraft:spruce_planks", "minecraft:lantern[hanging=false]"),
        (0, -35, "minecraft:prismarine_bricks", "minecraft:light_blue_concrete"),
    ]
    for ox, oz, base, top in obelisks:
        fill(ox - 1, W, oz - 1, ox + 1, W + 4, oz + 1, base)
        fill(ox, W + 5, oz, ox, W + 5, oz, top)
        setb(ox, W + 6, oz, "minecraft:sea_lantern")
    ring_pillars(cx, cz, 12.6, 8, "minecraft:quartz_pillar[axis=y]", "minecraft:gold_block", 4,
                 "minecraft:sea_lantern", math.pi / 8)
    label(0, 14, 0, "神 界 中 枢", "五方神考殿 · 由五神殿入口进入", "gold")


# ------------------------------------------------------------------
# 修罗剑冢
# ------------------------------------------------------------------
def build_asura():
    cx, cz = SITES["asura"]
    disc(cx, cz, 15.6, "minecraft:deepslate_tiles")
    disc(cx, cz, 10.5, "minecraft:polished_blackstone")
    disc(cx, cz, 5.0, "minecraft:polished_blackstone_bricks")
    ring(cx, cz, 11.3, 10.7, "minecraft:red_nether_bricks")
    # 外围低墙 + 立柱，保留南侧入口
    for dx, dz in [(-11, -8), (11, -8), (-13, 0), (13, 0)]:
        pillar(cx + dx, cz + dz, "minecraft:polished_blackstone_bricks", "minecraft:gold_block", 5,
               "minecraft:redstone_lamp[lit=true]")
    # 中央巨剑：剑身插入地面，高 18 格
    fill(cx, W, cz, cx, W + 13, cz, "minecraft:iron_block")
    fill(cx, W + 2, cz, cx, W + 13, cz, "minecraft:polished_blackstone_bricks")
    fill(cx - 4, W + 8, cz, cx + 4, W + 8, cz, "minecraft:polished_blackstone_bricks")
    fill(cx - 5, W + 8, cz, cx - 5, W + 8, cz, "minecraft:gold_block")
    fill(cx + 5, W + 8, cz, cx + 5, W + 8, cz, "minecraft:gold_block")
    fill(cx, W + 9, cz, cx, W + 12, cz, "minecraft:netherite_block")
    setb(cx, W + 14, cz, "minecraft:redstone_block")
    # 三座剑碑（试炼点）：西 / 东 / 北
    for i, (dx, dz) in enumerate([(-8, 0), (8, 0), (0, -9)], 1):
        px, pz = cx + dx, cz + dz
        fill(px, W, pz, px, W + 1, pz, "minecraft:polished_blackstone")
        setb(px, W + 2, pz, "minecraft:redstone_lamp[lit=true]")
        marker(px + 0.5, W + 1.2, pz + 0.5, f"dl_gt_asura_s{i}")
    ring(cx, cz, 14.2, 13.6, "minecraft:cracked_polished_blackstone_bricks")
    label(cx, 10, cz, "修 罗 剑 冢", "依次参悟三座剑碑 · 击败修罗剑影", "dark_red")
    # 南侧入口灯柱
    for sx in (-3, 3):
        pillar(cx + sx, cz + 14, "minecraft:deepslate_bricks", "minecraft:sea_lantern", 3)
    # 场地内散落剑碑装饰
    for ox, oz in [(-12, 5), (12, 5), (-12, -5), (12, -5)]:
        fill(cx + ox - 1, W, cz + oz, cx + ox + 1, W + 1, cz + oz, "minecraft:polished_blackstone_bricks")
        setb(cx + ox, W + 2, cz + oz, "minecraft:soul_lantern[hanging=false]")


# ------------------------------------------------------------------
# 天使圣殿
# ------------------------------------------------------------------
def build_angel():
    cx, cz = SITES["angel"]
    disc(cx, cz, 15.6, "minecraft:quartz_bricks")
    disc(cx, cz, 10.4, "minecraft:smooth_quartz")
    disc(cx, cz, 4.8, "minecraft:chiseled_quartz_block")
    ring(cx, cz, 11.4, 10.7, "minecraft:gold_block")
    # 八柱环廊，开放穹顶（中空采光）
    for i in range(8):
        a = math.tau * i / 8 + math.pi / 8
        px, pz = round(cx + math.cos(a) * 11.4), round(cz + math.sin(a) * 11.4)
        fill(px, W, pz, px, W + 8, pz, "minecraft:quartz_pillar[axis=y]")
        setb(px, W + 9, pz, "minecraft:gold_block")
        setb(px, W + 10, pz, "minecraft:sea_lantern")
    # 顶部环形梁
    ring(cx, cz, 12.4, 10.7, "minecraft:quartz_slab[type=bottom]", W + 9)
    # 中央圣坛：金白晶台
    fill(cx - 1, W, cz - 1, cx + 1, W, cz + 1, "minecraft:chiseled_quartz_block")
    setb(cx, W + 1, cz, "minecraft:gold_block")
    setb(cx, W + 2, cz, "minecraft:sea_lantern")
    # 四座圣火台，按 南→东→北→西 依次点燃
    points = [(0, 8), (8, 0), (0, -8), (-8, 0)]
    for i, (dx, dz) in enumerate(points, 1):
        px, pz = cx + dx, cz + dz
        fill(px, W, pz, px, W, pz, "minecraft:gold_block")
        setb(px, W + 1, pz, "minecraft:sea_lantern")
        marker(px + 0.5, W + 1.2, pz + 0.5, f"dl_gt_angel_s{i}")
    # 四角飞羽柱
    for ox, oz in [(-12, -12), (12, -12), (-12, 12), (12, 12)]:
        pillar(cx + ox, cz + oz, "minecraft:quartz_block", "minecraft:gold_block", 6, "minecraft:sea_lantern")
    label(cx, 12, cz, "天 使 圣 殿", "依次点亮四座圣火台 · 击败堕天使幻影", "gold")


# ------------------------------------------------------------------
# 罗刹魔殿
# ------------------------------------------------------------------
def build_rakshasa():
    cx, cz = SITES["rakshasa"]
    disc(cx, cz, 15.2, "minecraft:blackstone")
    disc(cx, cz, 10.2, "minecraft:polished_blackstone")
    ring(cx, cz, 10.8, 10.2, "minecraft:gilded_blackstone")
    disc(cx, cz, 5.0, "minecraft:gilded_blackstone")
    # 八根黑曜石/紫晶柱
    for i in range(8):
        a = math.tau * i / 8 + math.pi / 8
        px, pz = round(cx + math.cos(a) * 10.6), round(cz + math.sin(a) * 10.6)
        fill(px, W, pz, px, W + 6, pz, "minecraft:polished_blackstone_bricks")
        setb(px, W + 7, pz, "minecraft:amethyst_block")
        setb(px, W + 8, pz, "minecraft:purple_stained_glass")
        setb(px, W + 9, pz, "minecraft:soul_lantern[hanging=false]")
    # 中央魔纹祭台
    fill(cx - 2, W, cz - 2, cx + 2, W + 1, cz + 2, "minecraft:crying_obsidian")
    setb(cx, W + 2, cz, "minecraft:netherite_block")
    setb(cx, W + 3, cz, "minecraft:amethyst_cluster")
    # 三道魔纹封印：北 / 西 / 东
    seals = [(0, -10), (-10, 0), (10, 0)]
    for i, (dx, dz) in enumerate(seals, 1):
        px, pz = cx + dx, cz + dz
        fill(px - 1, W, pz - 1, px + 1, W, pz + 1, "minecraft:crying_obsidian")
        setb(px, W + 1, pz, "minecraft:purple_stained_glass")
        marker(px + 0.5, W + 1.2, pz + 0.5, f"dl_gt_rakshasa_s{i}")
    # 入口两侧黑石灯柱
    for sx in (-3, 3):
        pillar(cx + sx, cz + 13, "minecraft:polished_blackstone_bricks", "minecraft:purple_stained_glass", 4,
               "minecraft:soul_lantern[hanging=false]")
    label(cx, 12, cz, "罗 刹 魔 殿", "依次解开三道魔纹 · 击败罗刹魔影", "dark_purple")


# ------------------------------------------------------------------
# 食神宴阁
# ------------------------------------------------------------------
def build_food():
    cx, cz = SITES["food"]
    disc(cx, cz, 16.2, "minecraft:spruce_planks")
    disc(cx, cz, 11.0, "minecraft:oak_planks")
    ring(cx, cz, 11.6, 10.9, "minecraft:gold_block")
    disc(cx, cz, 4.2, "minecraft:spruce_planks")
    # 八柱宴阁，木构开敞
    for i in range(8):
        a = math.tau * i / 8 + math.pi / 8
        px, pz = round(cx + math.cos(a) * 11.4), round(cz + math.sin(a) * 11.4)
        fill(px, W, pz, px, W + 6, pz, "minecraft:dark_oak_log[axis=y]")
        setb(px, W + 7, pz, "minecraft:red_wool")
        setb(px, W + 8, pz, "minecraft:lantern[hanging=false]")
    ring(cx, cz, 12.6, 10.8, "minecraft:spruce_slab[type=bottom]", W + 7)
    # 中央宴席：长桌 + 南瓜派/蛋糕装饰
    fill(cx - 3, W, cz - 2, cx + 3, W, cz + 2, "minecraft:oak_fence")
    fill(cx - 3, W + 1, cz - 2, cx + 3, W + 1, cz + 2, "minecraft:oak_slab[type=top]")
    setb(cx, W + 2, cz, "minecraft:cake")
    setb(cx - 2, W + 2, cz, "minecraft:jack_o_lantern[facing=north]")
    setb(cx + 2, W + 2, cz, "minecraft:jack_o_lantern[facing=north]")
    # 五味台（可任意顺序）
    stations = [
        (0, 8, "minecraft:barrel", "面包 · 麦香"),
        (8, 2, "minecraft:smoker", "熟牛排 · 炙烤"),
        (5, -7, "minecraft:gold_block", "金苹果 · 金辉"),
        (-5, -7, "minecraft:crafting_table", "蛋糕 · 甜点"),
        (-8, 2, "minecraft:honey_block", "蜂蜜瓶 · 甘蜜"),
    ]
    for i, (dx, dz, block, _name) in enumerate(stations, 1):
        px, pz = cx + dx, cz + dz
        fill(px - 1, W, pz - 1, px + 1, W, pz + 1, "minecraft:spruce_planks")
        setb(px, W + 1, pz, block)
        marker(px + 0.5, W + 1.2, pz + 0.5, f"dl_gt_food_s{i}")
    # 四角南瓜灯
    for ox, oz in [(-13, -13), (13, -13), (-13, 13), (13, 13)]:
        pillar(cx + ox, cz + oz, "minecraft:spruce_fence", "minecraft:jack_o_lantern[facing=north]", 4)
    label(cx, 12, cz, "食 神 宴 阁", "携五样食材 · 逐一呈上五味台", "gold")


# ------------------------------------------------------------------
# 九彩莲台
# ------------------------------------------------------------------
def build_jiucai():
    cx, cz = SITES["jiucai"]
    disc(cx, cz, 17.2, "minecraft:smooth_quartz")
    disc(cx, cz, 13.6, "minecraft:prismarine_bricks")
    ring(cx, cz, 12.2, 11.6, "minecraft:gold_block")
    # 九色花瓣：南起顺时针九瓣
    colors = [
        ("minecraft:red_concrete", "red"),
        ("minecraft:orange_concrete", "orange"),
        ("minecraft:yellow_concrete", "yellow"),
        ("minecraft:lime_concrete", "lime"),
        ("minecraft:blue_concrete", "blue"),
        ("minecraft:purple_concrete", "purple"),
        ("minecraft:magenta_concrete", "magenta"),
        ("minecraft:cyan_concrete", "cyan"),
        ("minecraft:pink_concrete", "pink"),
    ]
    # 从正南 (angle=90°) 起每 40° 一瓣
    for i in range(9):
        a = math.radians(90 + i * 40)
        px = round(cx + math.cos(a) * 8.6)
        pz = round(cz + math.sin(a) * 8.6)
        block = colors[i][0]
        fill(px - 1, W, pz - 1, px + 1, W, pz + 1, block)
        setb(px, W, pz, "minecraft:glowstone")
        marker(px + 0.5, W + 1.2, pz + 0.5, f"dl_gt_jiucai_s{i + 1}")
    # 中央九彩莲台
    fill(cx - 3, W, cz - 3, cx + 3, W, cz + 3, "minecraft:quartz_bricks")
    fill(cx - 2, W + 1, cz - 2, cx + 2, W + 1, cz + 2, "minecraft:prismarine_bricks")
    fill(cx - 1, W + 2, cz - 1, cx + 1, W + 2, cz + 1, "minecraft:white_stained_glass")
    setb(cx, W + 3, cz, "minecraft:sea_lantern")
    setb(cx, W + 4, cz, "minecraft:end_rod[facing=up]")
    # 莲台周围九根彩色灯柱
    light_blocks = ["red_wool", "orange_wool", "yellow_wool", "lime_wool", "blue_wool",
                    "purple_wool", "magenta_wool", "cyan_wool", "pink_wool"]
    for i in range(9):
        a = math.radians(90 + i * 40 + 20)
        px = round(cx + math.cos(a) * 14.4)
        pz = round(cz + math.sin(a) * 14.4)
        fill(px, W, pz, px, W + 3, pz, "minecraft:quartz_pillar[axis=y]")
        setb(px, W + 4, pz, "minecraft:" + light_blocks[i])
        setb(px, W + 5, pz, "minecraft:end_rod[facing=up]")
    label(cx, 16, cz, "九 彩 莲 台", "携带九色染料 · 按红橙黄绿蓝紫品红青粉顺序踏过九瓣", "light_purple")


def main():
    cmds.extend([
        "# V1.4.0 神域：中央神界中枢 + 修罗剑冢 / 天使圣殿 / 罗刹魔殿 / 食神宴阁 / 九彩莲台",
        "kill @e[type=!minecraft:player,tag=dl_god_decor]",
        "kill @e[type=!minecraft:player,tag=dl_god_boss]",
        "# 清空旧神域建筑范围，再重建（仅一次性）",
        "fill -64 -20 -74 64 30 58 minecraft:air",
    ])
    build_hub()
    build_asura()
    build_angel()
    build_rakshasa()
    build_food()
    build_jiucai()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(cmds) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(cmds)} commands)")


if __name__ == "__main__":
    main()