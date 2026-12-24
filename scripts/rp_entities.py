# -*- coding: utf-8 -*-
"""v13 S 级实体 3D 精模：16 种魂兽、23 位剧情 NPC 人形、3 种杀戮竞技场对手。

全部使用 rp_core.Model 多立方体建模（非原版生物贴图改色），由 ItemDisplay 承载。
CMD 分配：
  6000~6015  魂兽 16 种（sb_*）
  6100~6102  竞技场对手（arena_t1~t3）
  7001~7019  人形剧情 NPC（npc_*）
  7020~7023  复用 Boss 模型（泰坦巨猿/天青牛蟒/冰帝/魔鲸王）
  7024~7026  杀戮之都 NPC（血衣/司仪/黑市老板）
"""
from rp_core import Model


# ====================================================================== 四足 / 蛇 / 蛛 等通用部件
def quad_legs(m, mat, x0, x1, z0, z1, top=10.5, bottom=0.0, thick=2.0, foot=None):
    """四条腿：x0..x1 为左腿范围（右腿 sym），z0..z1 为前后腿范围。"""
    for (za, zb) in ((z0, z0 + thick), (z1 - thick, z1)):
        m.sym(mat, (x0, bottom, za), (x1, top, zb))
        if foot:
            m.sym(foot, (x0 - 0.2, bottom, za - 0.3), (x1 + 0.2, bottom + 1.0, zb + 0.5))


def tail_seg(m, mat, pts, w=1.0, tag="tail"):
    """沿折线用方块堆出尾巴（pts: [(x,y,z), ...] 中心点）。"""
    for (x, y, z) in pts:
        m.box(tag, (x - w / 2, y - w / 2, z - w / 2), (x + w / 2, y + w / 2, z + w / 2))


# ====================================================================== 16 种魂兽
def sb_mandala_snake():
    m = Model("sb_mandala_snake", gui_rotation=(20, 215, 0), gui_scale=0.5)
    m.mat("main", "scale", "#2f9a3a", "#b8ff8a"); m.mat("belly", "scale", "#d8e8a0", "#f8ffd0")
    m.mat("dark", "dark", "#143a1c", "#2a6a34"); m.mat("petal", "petal", "#8a3ad0", "#f0c8ff")
    m.mat("glow", "glow", "#c04aff", "#f8e8ff"); m.mat("eye", "eye", "#ffe04a", "#fffbd0")
    m.mat("fang", "bone", "#f8f4e0", "#b0a888")
    # 盘蛇底座两圈
    for i, (inset, y) in enumerate([(1.0, 0.2), (2.4, 2.0)]):
        m.box("main", (1.5 + inset, y, 3.5 + inset), (14.5 - inset, y + 1.8, 12.5 - inset))
        m.box("dark", (1.7 + inset, y + 1.8, 3.7 + inset), (14.3 - inset, y + 2.05, 12.3 - inset))
        m.box("belly", (4.5 + inset, y + 0.1, 3.2 + inset), (11.5 - inset, y + 1.6, 3.9 + inset))
    # 立起蛇颈
    m.box("main", (7.0, 3.8, 8.0), (9.6, 9.5, 10.6)); m.box("belly", (7.4, 4.0, 7.6), (9.2, 9.2, 8.3))
    m.box("main", (6.0, 9.0, 6.8), (10.4, 13.6, 10.4)); m.box("belly", (6.6, 9.2, 6.3), (9.8, 13.2, 7.0))
    # 头
    m.box("main", (4.8, 13.2, 4.8), (11.2, 16.6, 9.2)); m.box("dark", (5.0, 13.2, 4.6), (11.0, 14.0, 8.6))
    m.sym("eye", (5.4, 14.8, 4.4), (6.7, 15.7, 5.0)); m.box("dark", (7.0, 13.6, 4.2), (9.0, 14.3, 4.8))
    # 曼陀罗花冠（环绕头后的紫色花瓣）
    for ang, (x, y) in enumerate([(2.2, 15.5), (4.4, 17.2), (7.0, 18.0), (11.6, 17.2), (13.8, 15.5), (1.8, 13.0), (14.2, 13.0)]):
        m.box("petal", (x - 1.1, y - 0.7, 9.0), (x + 1.1, y + 1.6, 10.0))
        m.box("glow", (x - 0.4, y + 0.2, 8.7), (x + 0.4, y + 1.2, 9.2))
    m.sym("fang", (5.6, 12.8, 4.3), (6.2, 13.6, 4.9)); m.box("glow", (7.4, 12.9, 4.1), (8.6, 13.3, 4.7))
    return m


def sb_man_face_spider():
    m = Model("sb_man_face_spider", gui_rotation=(25, 220, 0), gui_scale=0.48)
    m.mat("main", "scale", "#3a1f4a", "#8a4ac0"); m.mat("dark", "dark", "#160a20", "#3a1c54")
    m.mat("face", "skin", "#d8c0a8", "#8a7460"); m.mat("hair", "dark", "#1c1010", "#3a2424")
    m.mat("eye", "eye", "#ff3a3a", "#ffe0e0"); m.mat("glow", "glow", "#c03aff", "#f4e0ff")
    m.mat("fang", "bone", "#f0e8d0", "#a89878")
    # 头胸部 + 巨大腹部
    m.box("main", (5.5, 6.2, 5.5), (10.5, 9.2, 9.5)); m.box("dark", (5.8, 9.0, 5.8), (10.2, 9.8, 9.2))
    m.box("main", (4.4, 8.0, 10.0), (11.6, 13.4, 15.0)); m.box("dark", (4.8, 12.8, 10.4), (11.2, 14.0, 14.6))
    for z in (10.8, 12.0, 13.2):
        m.box("glow", (7.3, 13.6, z), (8.7, 14.5, z + 0.8))
    # 人面（正面脸部浮雕）
    m.box("face", (5.6, 6.4, 4.0), (10.4, 10.8, 5.6)); m.box("hair", (5.2, 10.2, 4.0), (10.8, 11.6, 5.8))
    m.box("hair", (5.2, 6.4, 4.1), (6.0, 10.6, 5.4)); m.box("hair", (10.0, 6.4, 4.1), (10.8, 10.6, 5.4))
    m.sym("eye", (6.3, 8.7, 3.7), (7.4, 9.4, 4.1)); m.box("dark", (9.0, 8.7, 3.7), (10.1, 9.4, 4.1))
    m.box("dark", (7.4, 6.7, 3.6), (8.6, 7.4, 4.1)); m.box("face", (7.0, 7.6, 3.6), (9.0, 8.3, 4.1))
    m.sym("fang", (6.5, 6.2, 3.5), (7.0, 6.9, 4.0)); m.sym("glow", (6.9, 9.3, 4.0), (7.8, 9.8, 4.4))
    # 八条节肢（四对，带尖刺）
    for side in (-1, 1):
        for z, reach, drop in [(5.8, 6.8, 2.2), (7.4, 7.6, 1.4), (9.2, 7.4, 1.6), (11.0, 6.6, 2.4)]:
            if side < 0:
                m.box("dark", (8 - reach, 8.6, z - 0.5), (6.2, 8.6 + 1.4, z + 0.5), rot=((6.6, 8.6, z), "z", 38))
                m.box("main", (8 - reach - 1.2, 8.6 - 2.4, z - 0.45), (8 - reach + 0.9, 8.6 + 1.2, z + 0.45), rot=((8 - reach + 0.8, 8.6 - 1.2, z), "z", -34))
                m.box("glow", (8 - reach - 1.8, 3.6 - drop + 1.4, z - 0.4), (8 - reach - 0.4, 4.8 - drop + 1.4, z + 0.4))
            else:
                m.box("dark", (9.8, 8.6, z - 0.5), (8 + reach, 8.6 + 1.4, z + 0.5), rot=((9.4, 8.6, z), "z", -38))
                m.box("main", (8 + reach - 0.9, 8.6 - 2.4, z - 0.45), (8 + reach + 1.2, 8.6 + 1.2, z + 0.45), rot=((8 + reach - 0.8, 8.6 - 1.2, z), "z", 34))
                m.box("glow", (8 + reach + 0.4, 3.6 - drop + 1.4, z - 0.4), (8 + reach + 1.8, 4.8 - drop + 1.4, z + 0.4))
    return m


def _wolf_base(m, main, main2, dark, fur, eye, glow, lean=False, size=1.0):
    # 躯干
    m.box(main, (4.8, 8.2, 4.4), (11.2, 12.8, 13.6))
    m.box(fur, (3.8, 10.6, 5.2), (12.2, 13.8, 12.6))
    m.box(main2, (5.6, 8.0, 5.4), (10.4, 9.2, 12.8))
    # 四条腿
    for (za, zb, w) in ((4.6, 6.6, 2.2), (11.0, 13.2, 2.6)):
        m.sym(main, (5.6, 0.0, za), (8.0, 9.2, zb))
        m.sym(dark, (5.4, 0.0, za - 0.3), (8.2, 1.2, zb + 0.5))
        m.sym(fur, (5.4, 6.8, za - 0.2), (8.2, 8.6, zb + 0.2))
    # 颈与头
    m.box(main, (6.2, 11.4, 2.6), (9.8, 15.2, 5.6))
    m.box(fur, (5.6, 13.6, 1.4), (10.4, 17.0, 5.8))
    m.box(main2, (4.6, 14.2, 0.2), (11.4, 16.6, 2.8))
    m.box(dark, (7.0, 14.4, -0.6), (9.0, 15.8, 1.0))
    # 双耳
    m.box(fur, (5.2, 16.8, 2.4), (6.6, 19.6, 3.8)); m.box(fur, (9.4, 16.8, 2.4), (10.8, 19.6, 3.8))
    m.sym(eye, (6.2, 15.4, 1.2), (7.3, 16.2, 1.8)); m.sym(glow, (6.3, 15.5, 0.9), (6.9, 16.0, 1.3))
    # 尾巴
    m.box(fur, (7.0, 11.2, 13.2), (9.0, 14.2, 15.8), rot=((8.0, 12.6, 14.4), "x", 36))
    m.box(fur, (7.4, 13.4, 14.6), (8.6, 15.6, 16.2), rot=((8.0, 14.4, 15.2), "x", 55))
    # 背脊鬃毛
    for z in (6.0, 7.8, 9.6, 11.4):
        m.box(glow if lean else fur, (7.6, 13.4, z), (8.4, 14.8, z + 1.1))
    return m


def sb_ghost_wolf():
    m = Model("sb_ghost_wolf", gui_rotation=(22, 220, 0), gui_scale=0.52)
    m.mat("main", "fur", "#1e2a44", "#4a5a80"); m.mat("main2", "dark", "#0e1424", "#26324e")
    m.mat("dark", "dark", "#080c16", "#141c30"); m.mat("fur", "fur", "#2c3e66", "#6a82b8")
    m.mat("eye", "eye", "#4ae0ff", "#e8ffff"); m.mat("glow", "glow", "#3ac8ff", "#d8f8ff")
    _wolf_base(m, "main", "main2", "dark", "fur", "eye", "glow")
    # 幽蓝鬼火背刺
    for z, y in [(6.2, 14.8), (8.0, 15.2), (9.8, 14.8)]:
        m.box("glow", (7.7, y, z), (8.3, y + 1.8, z + 0.8))
    return m


def sb_gale_wolf():
    m = Model("sb_gale_wolf", gui_rotation=(22, 220, 0), gui_scale=0.52)
    m.mat("main", "fur", "#3a8a8a", "#b8f0e8"); m.mat("main2", "dark", "#1a4a50", "#3a8088")
    m.mat("dark", "dark", "#0e2a30", "#1a4a50"); m.mat("fur", "feather", "#6ad0c8", "#e8fffc")
    m.mat("eye", "eye", "#ffff6a", "#ffffe0"); m.mat("glow", "glow", "#7af0e0", "#f0fffe")
    _wolf_base(m, "main", "main2", "dark", "fur", "eye", "glow", lean=True)
    # 风刃翼状肩刺
    m.sym("fur", (3.4, 12.4, 6.4), (5.4, 15.4, 9.4), rot=((5.0, 13.8, 7.8), "z", 24))
    m.sym("glow", (2.6, 13.6, 6.8), (4.4, 14.8, 8.8), rot=((4.4, 14.2, 7.8), "z", 24))
    m.sym("fur", (2.6, 13.2, 10.4), (4.8, 14.6, 12.6), rot=((4.4, 14.0, 11.4), "z", 30))
    return m


def sb_ice_snow_fox():
    m = Model("sb_ice_snow_fox", gui_rotation=(22, 220, 0), gui_scale=0.52)
    m.mat("main", "fur", "#e8f4ff", "#ffffff"); m.mat("main2", "ice", "#b8dcf8", "#ffffff")
    m.mat("dark", "dark", "#4a78a8", "#9ac8f0"); m.mat("fur", "ice", "#c8e8ff", "#ffffff")
    m.mat("eye", "eye", "#3a9aff", "#e8f8ff"); m.mat("glow", "glow", "#8ad8ff", "#f8ffff")
    m.mat("gem", "crystal", "#5ab8f0", "#e8faff")
    _wolf_base(m, "main", "main2", "dark", "fur", "eye", "glow", lean=True)
    # 九尾扇（乘 1 倍，配色冰蓝）
    tails = [(-50, 7.6, 13.4), (-32, 8.8, 13.6), (-16, 10.4, 13.8), (0, 10.2, 14.0), (16, 9.8, 13.8), (32, 8.8, 13.6), (50, 7.6, 13.4), (-24, 6.2, 13.2), (24, 6.2, 13.2)]
    for ang, tx, ty in tails:
        m.box("fur", (tx - 1.0, ty, 13.6), (tx + 1.0, ty + 4.2, 15.0), rot=((tx, ty + 0.6, 14.3), "y", ang * 0.35))
        m.box("glow", (tx - 0.4, ty + 3.2, 14.6), (tx + 0.4, ty + 4.8, 15.4))
    # 头冠冰晶
    m.box("gem", (7.4, 16.8, 2.0), (8.6, 19.4, 3.0)); m.sym("gem", (5.6, 17.0, 2.2), (6.6, 18.6, 3.0))
    return m


def sb_amethyst_wing_lion():
    m = Model("sb_amethyst_wing_lion", gui_rotation=(22, 220, 0), gui_scale=0.5)
    m.mat("main", "fur", "#d8b04a", "#fff0a0"); m.mat("mane", "fur", "#6a3ab8", "#b48af0")
    m.mat("dark", "dark", "#2a1648", "#5a34a0"); m.mat("gem", "crystal", "#a04af0", "#f0d8ff")
    m.mat("glow", "glow", "#c86aff", "#fbf0ff"); m.mat("eye", "eye", "#ffd84a", "#fffbe0")
    # 狮躯
    m.box("main", (4.8, 8.2, 4.8), (11.2, 12.8, 12.8)); m.box("main", (5.6, 8.0, 5.4), (10.4, 9.2, 12.2))
    for (za, zb) in ((4.8, 6.8), (10.4, 12.4)):
        m.sym("main", (5.4, 0.0, za), (8.0, 9.4, zb)); m.sym("dark", (5.2, 0.0, za - 0.3), (8.2, 1.4, zb + 0.5))
    # 鬃毛环
    m.box("mane", (5.4, 10.8, 1.4), (10.6, 16.8, 6.6)); m.box("dark", (5.8, 11.4, 1.8), (10.2, 16.2, 5.8))
    m.box("main", (6.0, 12.6, 0.4), (10.0, 15.6, 2.6)); m.box("dark", (7.2, 14.2, -0.2), (8.8, 15.2, 0.8))
    m.sym("eye", (6.4, 14.2, 0.2), (7.4, 15.0, 0.7)); m.box("dark", (6.6, 12.8, -0.2), (9.4, 13.4, 0.4))
    for i, ang in enumerate((-38, -12, 12, 38)):
        m.sym("mane", (4.2 + i * 0.8, 11.0, 7.4), (6.4 + i * 0.8, 16.0 - i * 0.6, 10.6), rot=((5.8, 13.4, 9.0), "z", ang))
    # 紫晶巨翼（双翼展开）
    for side in (-1, 1):
        for k, (ang, length, y) in enumerate([(12, 9.5, 13.2), (-6, 10.5, 11.2), (-22, 9.0, 9.2)]):
            if side < 0:
                m.box("gem", (8 - 1.6 - length, y, 9.8), (8 - 1.4, y + 2.4, 10.8), rot=((5.8, y + 1.2, 10.3), "z", -ang - 8))
                m.box("glow", (8 - 1.8 - length, y + 0.8, 10.8), (8 - 2.2, y + 1.6, 11.2), rot=((5.8, y + 1.2, 10.3), "z", -ang - 8))
            else:
                m.box("gem", (9.4, y, 9.8), (9.6 + length, y + 2.4, 10.8), rot=((10.2, y + 1.2, 10.3), "z", ang + 8))
                m.box("glow", (9.8, y + 0.8, 10.8), (10.2 + length, y + 1.6, 11.2), rot=((10.2, y + 1.2, 10.3), "z", ang + 8))
    # 晶冠与尾晶
    m.box("gem", (7.2, 16.6, 2.6), (8.8, 19.4, 4.0)); m.sym("gem", (5.6, 16.8, 3.0), (6.8, 18.6, 4.0))
    m.box("main", (6.6, 11.8, 12.6), (9.4, 13.4, 14.6)); m.box("gem", (7.2, 13.4, 13.6), (8.8, 16.4, 14.8))
    return m


def sb_earth_bear():
    m = Model("sb_earth_bear", gui_rotation=(22, 220, 0), gui_scale=0.5)
    m.mat("main", "fur", "#7a4a2a", "#c08a5a"); m.mat("fur2", "fur", "#a06a3e", "#e0aa78")
    m.mat("dark", "dark", "#3a2014", "#60381e"); m.mat("rock", "grain", "#7a7468", "#b8b0a0")
    m.mat("glow", "glow", "#ffb04a", "#fff0c0"); m.mat("eye", "eye", "#ff8a2a", "#fff0b0")
    m.mat("claw", "bone", "#e8e0c8", "#8a8068")
    # 粗壮躯干
    m.box("main", (3.8, 6.8, 4.6), (12.2, 15.4, 12.8)); m.box("fur2", (4.6, 9.0, 3.8), (11.4, 14.4, 6.0))
    m.box("fur2", (6.4, 7.4, 4.2), (9.6, 11.6, 5.2))
    # 背部岩石甲
    for (x0, x1, y, z0, z1) in [(4.2, 7.0, 15.0, 6.0, 10.8), (9.0, 11.8, 15.0, 6.0, 10.8), (6.4, 9.6, 15.6, 7.0, 11.8), (4.6, 7.2, 14.6, 10.0, 12.4), (8.8, 11.4, 14.6, 10.0, 12.4)]:
        m.box("rock", (x0, y, z0), (x1, y + 1.6, z1))
    # 巨掌与腿
    m.sym("main", (4.0, 0.2, 5.0), (8.0, 7.6, 9.6)); m.sym("dark", (3.8, 0.0, 4.8), (8.2, 1.4, 9.8))
    m.sym("fur2", (2.6, 6.8, 5.2), (5.6, 13.8, 9.4)); m.sym("main", (2.2, 1.6, 5.0), (5.6, 8.0, 9.8))
    for k in range(3):
        m.sym("claw", (2.4 + k * 1.1, 1.2, 4.4), (3.2 + k * 1.1, 2.0, 5.2))
    # 头
    m.box("main", (5.0, 13.8, 2.2), (11.0, 18.4, 7.2)); m.box("fur2", (5.8, 14.4, 1.2), (10.2, 17.0, 3.2))
    m.box("dark", (7.0, 14.2, 0.6), (9.0, 15.2, 1.4)); m.box("fur2", (4.6, 17.6, 3.0), (6.6, 19.2, 4.6)); m.box("fur2", (9.4, 17.6, 3.0), (11.4, 19.2, 4.6))
    m.sym("eye", (6.2, 16.2, 1.6), (7.2, 17.0, 2.2)); m.sym("glow", (6.4, 16.3, 1.3), (7.0, 16.8, 1.7))
    return m


def sb_dark_gold_bear():
    m = Model("sb_dark_gold_bear", gui_rotation=(22, 220, 0), gui_scale=0.5)
    m.mat("main", "fur", "#2a2622", "#54483a"); m.mat("fur2", "dark", "#141210", "#2e2820")
    m.mat("dark", "dark", "#0a0908", "#1e1a14"); m.mat("gold", "gold", "#c89a2a", "#ffe68a")
    m.mat("claw", "metal", "#d8c070", "#fff4b0"); m.mat("eye", "eye", "#ff3a2a", "#ffe0c0")
    m.mat("glow", "glow", "#ff8a2a", "#fff0c0")
    # 更庞大的躯干
    m.box("main", (3.2, 6.4, 4.4), (12.8, 16.0, 13.2)); m.box("fur2", (4.2, 9.2, 3.6), (11.8, 14.8, 5.8))
    for (x0, x1, y) in [(3.8, 7.0, 15.6), (9.0, 12.2, 15.6), (6.2, 9.8, 16.2)]:
        m.box("gold", (x0, y, 6.0), (x1, y + 0.9, 11.8))
    # 恶魔长爪前臂
    m.sym("main", (3.8, 0.4, 5.0), (8.0, 8.2, 9.8)); m.sym("dark", (3.6, 0.0, 4.8), (8.2, 1.6, 10.0))
    m.sym("fur2", (2.0, 7.0, 5.0), (5.8, 14.6, 9.8)); m.sym("main", (1.6, 1.4, 4.8), (5.8, 8.4, 10.0))
    for k in range(4):
        m.sym("claw", (1.6 + k * 1.05, 0.4, 3.6), (2.5 + k * 1.05, 1.4, 4.8))
    m.sym("gold", (1.6, 7.0, 5.0), (5.8, 7.8, 9.8))
    # 头
    m.box("main", (4.8, 14.0, 1.8), (11.2, 19.0, 7.0)); m.box("gold", (5.4, 15.4, 1.2), (10.6, 16.2, 2.6))
    m.box("dark", (7.0, 14.4, 0.6), (9.0, 15.5, 1.4)); m.box("fur2", (4.4, 18.0, 3.0), (6.6, 20.0, 4.8)); m.box("fur2", (9.4, 18.0, 3.0), (11.6, 20.0, 4.8))
    m.sym("eye", (6.2, 16.6, 1.4), (7.3, 17.4, 2.0)); m.sym("glow", (6.4, 16.7, 1.1), (7.0, 17.2, 1.5))
    m.sym("claw", (5.0, 18.6, 3.2), (5.8, 21.6, 4.2)); m.sym("claw", (10.2, 18.6, 3.2), (11.0, 21.6, 4.2))
    return m


def sb_polar_snow_ape():
    m = Model("sb_polar_snow_ape", gui_rotation=(22, 220, 0), gui_scale=0.5)
    m.mat("main", "fur", "#e8eef4", "#ffffff"); m.mat("fur2", "ice", "#b8d4e8", "#f0fbff")
    m.mat("dark", "dark", "#5a7890", "#a8c8e0"); m.mat("ice", "crystal", "#5ab8f0", "#e0f8ff")
    m.mat("eye", "eye", "#4ad8ff", "#f0ffff"); m.mat("glow", "glow", "#7ae8ff", "#f8ffff")
    m.mat("skin", "skin", "#8aa8c0", "#d8ecf8")
    # 倒三角巨猿躯干
    m.box("main", (3.4, 7.4, 5.0), (12.6, 16.2, 11.2)); m.box("fur2", (4.8, 8.6, 4.6), (11.2, 14.0, 5.4))
    m.box("skin", (5.4, 8.0, 4.3), (10.6, 13.0, 5.0))
    for y in (9.2, 10.8, 12.4):
        m.box("fur2", (6.2, y, 4.1), (9.8, y + 0.8, 4.5))
    # 冰晶背甲
    for (x0, x1, y, z) in [(4.2, 7.0, 15.6, 10.6), (9.0, 11.8, 15.6, 10.6), (6.4, 9.6, 16.2, 10.8)]:
        m.box("ice", (x0, y, z), (x1, y + 2.4, z + 1.0))
    # 长臂与冰拳
    m.sym("fur2", (0.8, 10.6, 5.6), (4.2, 15.4, 10.2)); m.sym("main", (-0.4, 4.6, 5.6), (3.8, 12.0, 10.2))
    m.sym("ice", (-0.8, 1.6, 5.0), (4.2, 6.0, 10.6)); m.sym("glow", (-1.0, 2.4, 8.2), (0.4, 4.6, 9.4))
    for k in range(3):
        m.sym("ice", (-0.8, 1.0, 5.6 + k * 1.4), (0.8, 2.0, 6.6 + k * 1.4))
    # 短腿与头
    m.sym("main", (4.6, 0.2, 6.8), (8.0, 8.0, 10.4)); m.sym("fur2", (4.4, 0.0, 6.6), (8.2, 1.6, 10.6))
    m.box("main", (5.6, 15.0, 4.2), (10.4, 19.4, 9.0)); m.box("skin", (5.8, 15.4, 3.4), (10.2, 17.6, 4.8))
    m.box("fur2", (5.4, 18.2, 4.2), (10.6, 19.8, 6.8)); m.sym("eye", (6.2, 17.2, 3.6), (7.4, 18.0, 4.0))
    m.box("glow", (7.5, 17.8, 3.3), (8.5, 18.6, 3.9)); m.sym("ice", (5.0, 19.0, 5.0), (6.2, 21.4, 6.2))
    return m


def sb_icefield_scorpion():
    m = Model("sb_icefield_scorpion", gui_rotation=(25, 220, 0), gui_scale=0.52)
    m.mat("ice", "ice", "#4a9ad8", "#d8f6ff"); m.mat("ice2", "crystal", "#2a6ab8", "#b8ecff")
    m.mat("white", "ice", "#d0f0ff", "#ffffff"); m.mat("dark", "dark", "#102440", "#244e80")
    m.mat("glow", "glow", "#4ae0ff", "#f0ffff"); m.mat("eye", "eye", "#8af0ff", "#ffffff")
    # 躯干甲节
    m.box("ice", (6.0, 8.0, 5.0), (10.0, 10.6, 9.0)); m.box("white", (6.6, 10.4, 5.4), (9.4, 11.0, 8.6))
    m.box("ice2", (5.8, 8.2, 8.8), (10.2, 11.0, 10.8)); m.box("ice", (6.2, 7.8, 10.6), (9.8, 10.4, 12.4))
    m.box("ice2", (6.6, 7.6, 12.2), (9.4, 9.8, 13.4)); m.box("glow", (7.4, 10.4, 9.2), (8.6, 11.0, 10.2))
    m.box("white", (6.6, 10.8, 5.2), (9.4, 12.2, 6.8)); m.sym("eye", (6.4, 9.2, 4.5), (7.4, 10.0, 4.9))
    # 双螯
    for side in (-1, 1):
        if side < 0:
            m.box("ice2", (2.4, 8.0, 4.4), (6.0, 9.8, 6.4), rot=((6.0, 8.8, 5.4), "y", -20))
            m.box("ice", (0.6, 6.4, 2.8), (4.4, 9.0, 5.0)); m.box("white", (0.4, 8.2, 2.4), (2.8, 9.2, 4.2)); m.box("white", (0.8, 6.0, 2.4), (3.0, 7.0, 4.2))
            m.box("glow", (0.6, 9.0, 2.6), (2.4, 9.6, 4.0))
        else:
            m.box("ice2", (10.0, 8.0, 4.4), (13.6, 9.8, 6.4), rot=((10.0, 8.8, 5.4), "y", 20))
            m.box("ice", (11.6, 6.4, 2.8), (15.4, 9.0, 5.0)); m.box("white", (13.2, 8.2, 2.4), (15.6, 9.2, 4.2)); m.box("white", (13.0, 6.0, 2.4), (15.2, 7.0, 4.2))
            m.box("glow", (13.6, 9.0, 2.6), (15.4, 9.6, 4.0))
    # 步足
    for side in (-1, 1):
        for z in (5.8, 7.4, 9.2, 10.8):
            if side < 0:
                m.box("ice2", (2.2, 8.6, z - 0.45), (6.2, 9.8, z + 0.45), rot=((6.4, 9.2, z), "z", 36))
                m.box("ice", (1.4, 3.8, z - 0.4), (3.0, 9.0, z + 0.4), rot=((2.2, 8.8, z), "z", -36))
            else:
                m.box("ice2", (9.8, 8.6, z - 0.45), (13.8, 9.8, z + 0.45), rot=((9.6, 9.2, z), "z", -36))
                m.box("ice", (13.0, 3.8, z - 0.4), (14.6, 9.0, z + 0.4), rot=((13.8, 8.8, z), "z", 36))
    # 高翘尾钩
    m.box("ice2", (6.8, 10.6, 12.6), (9.2, 13.4, 14.4), rot=((8, 11.2, 13.4), "x", -24))
    m.box("ice", (6.6, 13.0, 12.6), (9.4, 15.6, 14.8), rot=((8, 13.6, 13.6), "x", -40))
    m.box("ice2", (6.8, 15.2, 10.4), (9.2, 17.6, 13.2), rot=((8, 16.0, 12.4), "x", 26))
    m.box("ice", (7.0, 16.0, 7.4), (9.0, 18.2, 11.0), rot=((8, 17.0, 10.4), "x", 42))
    m.box("white", (7.2, 15.0, 5.6), (8.8, 17.2, 8.2)); m.box("glow", (7.4, 13.6, 4.8), (8.6, 15.6, 6.2))
    return m


def sb_purple_thunder_eagle():
    m = Model("sb_purple_thunder_eagle", gui_rotation=(18, 215, 0), gui_scale=0.48)
    m.mat("main", "feather", "#5a2a9a", "#c88af8"); m.mat("wing", "feather", "#3a1a6a", "#9a5ae0")
    m.mat("dark", "dark", "#1c0e36", "#40246e"); m.mat("gold", "gold", "#e0b030", "#fff0a0")
    m.mat("glow", "glow", "#d08aff", "#fbf0ff"); m.mat("eye", "eye", "#ffe04a", "#fffbd0")
    m.mat("beak", "gold", "#e0a020", "#fff0a0"); m.mat("claw", "bone", "#f0e8d0", "#a09070")
    # 躯干与头
    m.box("main", (6.0, 8.4, 5.4), (10.0, 14.2, 10.2)); m.box("dark", (6.6, 8.8, 4.8), (9.4, 13.2, 6.0))
    m.box("main", (6.0, 13.8, 3.6), (10.0, 17.0, 8.0)); m.box("dark", (8.2, 14.4, 2.4), (9.8, 15.8, 4.0))
    m.box("beak", (8.2, 14.2, 1.2), (9.8, 15.6, 2.8)); m.box("gold", (8.3, 14.0, 0.8), (9.7, 14.8, 1.6))
    m.sym("eye", (6.8, 15.0, 3.2), (7.8, 15.8, 3.8))
    # 雷冠羽
    for i, (x, h, ang) in enumerate([(6.6, 2.6, 22), (7.8, 3.4, 0), (9.2, 2.6, -22)]):
        m.box("glow", (x - 0.5, 16.8, 5.0), (x + 0.5, 16.8 + h, 6.0), rot=((x, 16.8, 5.5), "z", ang))
    # 展开双翼（三层飞羽）
    for side in (-1, 1):
        for k, (ang, length, y) in enumerate([(20, 9.0, 12.6), (4, 11.0, 10.6), (-12, 10.0, 8.6)]):
            if side < 0:
                m.box("wing", (8 - 1.8 - length, y, 8.4), (8 - 1.6, y + 2.6, 9.6), rot=((6.4, y + 1.3, 9.0), "z", -ang - 10))
                m.box("glow", (8 - 2.0 - length, y + 1.0, 9.4), (8 - 2.4, y + 1.8, 9.8), rot=((6.4, y + 1.3, 9.0), "z", -ang - 10))
            else:
                m.box("wing", (9.6, y, 8.4), (9.8 + length, y + 2.6, 9.6), rot=((9.6, y + 1.3, 9.0), "z", ang + 10))
                m.box("glow", (9.8, y + 1.0, 9.4), (10.2 + length, y + 1.8, 9.8), rot=((9.6, y + 1.3, 9.0), "z", ang + 10))
    # 尾羽与爪
    for ang in (-16, 0, 16):
        m.box("wing", (7.4, 5.6, 10.2), (8.6, 9.0, 12.0), rot=((8.0, 8.6, 11.0), "x", 40 + ang))
        m.box("glow", (7.8, 5.2, 11.4), (8.2, 6.4, 12.4), rot=((8.0, 8.6, 11.0), "x", 40 + ang))
    m.sym("claw", (6.2, 2.6, 6.0), (7.2, 8.8, 7.2)); m.sym("claw", (5.4, 2.2, 5.6), (7.6, 3.2, 7.6))
    for k in range(3):
        m.sym("claw", (5.4 + k * 0.7, 1.8, 5.2), (6.1 + k * 0.7, 3.2, 6.0))
    return m


def sb_crypt_spider_empress():
    m = Model("sb_crypt_spider_empress", gui_rotation=(25, 220, 0), gui_scale=0.5)
    m.mat("main", "scale", "#6a5a1a", "#d8c04a"); m.mat("dark", "dark", "#1c1608", "#4a3c14")
    m.mat("glow", "glow", "#ffe04a", "#fffbe0"); m.mat("eye", "eye", "#ff3a2a", "#ffe0c0")
    m.mat("gold", "gold", "#c89a2a", "#ffe68a"); m.mat("fang", "bone", "#f0e8d0", "#a89878")
    # 巨大腹部与头胸
    m.box("main", (4.0, 9.0, 9.6), (12.0, 15.0, 15.4)); m.box("dark", (4.4, 14.6, 10.0), (11.6, 15.8, 15.0))
    m.box("gold", (5.2, 15.6, 11.0), (10.8, 16.2, 14.2)); m.box("main", (5.4, 6.4, 5.0), (10.6, 9.8, 9.8))
    # 腹部金纹与毒囊
    for z in (11.0, 12.4, 13.8):
        m.box("gold", (5.0, 11.0, z), (11.0, 11.7, z + 0.7))
    m.box("glow", (7.0, 15.8, 12.0), (9.0, 17.0, 13.0))
    # 头与鳌肢
    m.box("dark", (5.8, 5.6, 3.4), (10.2, 8.6, 5.8)); m.box("gold", (6.0, 8.2, 3.6), (10.0, 9.2, 5.6))
    m.sym("eye", (6.2, 7.2, 3.0), (7.4, 8.0, 3.5)); m.box("eye", (7.6, 7.4, 2.9), (8.4, 8.0, 3.4))
    m.sym("fang", (6.2, 4.8, 3.0), (7.0, 6.2, 3.8)); m.box("glow", (7.4, 5.2, 2.8), (8.6, 5.9, 3.4))
    # 皇冠角
    for x, h in [(6.0, 2.4), (7.4, 3.4), (8.6, 3.4), (10.0, 2.4)]:
        m.box("gold", (x - 0.5, 9.0, 4.0), (x + 0.5, 9.0 + h, 5.0))
    # 八足
    for side in (-1, 1):
        for z, reach, drop in [(5.6, 6.6, 2.4), (7.2, 7.6, 1.4), (9.0, 7.6, 1.2), (10.8, 6.8, 2.0)]:
            if side < 0:
                m.box("dark", (8 - reach, 8.4, z - 0.5), (6.4, 9.8, z + 0.5), rot=((6.6, 8.6, z), "z", 38))
                m.box("main", (8 - reach - 1.0, 8.4 - 2.6, z - 0.45), (8 - reach + 1.0, 8.4 + 1.0, z + 0.45), rot=((8 - reach + 0.8, 8.4 - 1.2, z), "z", -34))
                m.box("gold", (8 - reach - 1.6, 4.0 - drop + 1.4, z - 0.4), (8 - reach - 0.2, 5.2 - drop + 1.4, z + 0.4))
            else:
                m.box("dark", (9.6, 8.4, z - 0.5), (8 + reach, 9.8, z + 0.5), rot=((9.4, 8.6, z), "z", -38))
                m.box("main", (8 + reach - 1.0, 8.4 - 2.6, z - 0.45), (8 + reach + 1.0, 8.4 + 1.0, z + 0.45), rot=((8 + reach - 0.8, 8.4 - 1.2, z), "z", 34))
                m.box("gold", (8 + reach + 0.2, 4.0 - drop + 1.4, z - 0.4), (8 + reach + 1.6, 5.2 - drop + 1.4, z + 0.4))
    return m


def sb_soul_eater_flower():
    m = Model("sb_soul_eater_flower", gui_rotation=(20, 215, 0), gui_scale=0.5)
    m.mat("petal", "petal", "#8a2a9a", "#f0a8ff"); m.mat("petal2", "petal", "#c03a5a", "#ffd0e0")
    m.mat("stem", "leaf", "#1e5a2a", "#6ad07a"); m.mat("leaf", "leaf", "#2a7a3a", "#8af09a")
    m.mat("mouth", "dark", "#2a0818", "#6a1438"); m.mat("fang", "bone", "#f8f4e0", "#b0a888")
    m.mat("glow", "glow", "#ff4a8a", "#ffe0f0"); m.mat("eye", "eye", "#ffe04a", "#fffbd0")
    # 根茎与藤蔓
    m.box("stem", (7.0, 0.2, 7.2), (9.0, 10.0, 9.2)); m.box("stem", (7.4, 9.6, 7.4), (8.6, 14.0, 8.8))
    for (x0, z0, ang) in [(2.2, 6.0, 26), (10.6, 6.0, -26), (2.6, 10.4, 22), (10.4, 10.4, -22)]:
        m.box("leaf", (x0, 0.2, z0), (x0 + 3.4, 0.9, z0 + 2.0), rot=((x0 + 1.7, 0.6, z0 + 1.0), "y", ang))
        m.box("stem", (x0 + 0.8, 0.8, z0 + 0.6), (x0 + 1.4, 4.2, z0 + 1.3), rot=((x0 + 1.1, 1.0, z0 + 1.0), "z", ang))
    # 妖花巨口（正面）
    m.box("mouth", (4.2, 12.8, 4.4), (11.8, 18.8, 8.0)); m.box("petal", (4.0, 13.2, 4.0), (5.2, 18.4, 8.2)); m.box("petal", (10.8, 13.2, 4.0), (12.0, 18.4, 8.2))
    m.box("petal", (4.8, 18.6, 4.2), (11.2, 20.0, 8.2)); m.box("mouth", (5.4, 14.0, 3.4), (10.6, 17.4, 5.2)); m.box("glow", (6.4, 14.8, 3.1), (9.6, 16.6, 3.6))
    for x in (5.6, 7.0, 8.4, 9.6):
        m.box("fang", (x, 16.6, 3.0), (x + 0.7, 17.8, 3.6)); m.box("fang", (x, 14.0, 3.0), (x + 0.7, 15.0, 3.6))
    # 外层大花瓣（放射）
    for ang, px in [(-52, 2.8), (-26, 4.4), (0, 5.4), (26, 4.4), (52, 2.8)]:
        m.box("petal2" if ang % 2 == 0 else "petal", (px - 1.1, 16.2, 8.2), (px + 1.1, 16.2 + 4.6, 9.8), rot=((px, 16.2, 9.0), "z", ang))
        m.box("glow", (px - 0.5, 18.2, 9.6), (px + 0.5, 20.0, 10.2), rot=((px, 16.2, 9.0), "z", ang))
    m.box("glow", (7.4, 18.2, 7.6), (8.6, 20.6, 8.4))
    m.sym("eye", (5.0, 14.6, 3.6), (6.0, 15.4, 4.0)); m.sym("eye", (10.0, 14.6, 3.6), (11.0, 15.4, 4.0))
    return m


def sb_golden_crocodile_king():
    m = Model("sb_golden_crocodile_king", gui_rotation=(20, 220, 0), gui_scale=0.5)
    m.mat("main", "scale", "#c89a1a", "#ffe86a"); m.mat("gold", "gold", "#e0b030", "#fff4b0")
    m.mat("dark", "dark", "#4a3408", "#8a6a18"); m.mat("belly", "scale", "#e8d080", "#fff8c0")
    m.mat("glow", "glow", "#ffe04a", "#fffbe0"); m.mat("eye", "eye", "#ff3a1a", "#ffe0c0")
    m.mat("crown", "crystal", "#ffdf4a", "#fff8c8")
    # 长躯与背甲
    m.box("main", (5.0, 4.4, 4.2), (11.0, 8.4, 14.6)); m.box("belly", (5.8, 4.2, 4.6), (10.2, 5.2, 14.0))
    for z in (5.0, 6.8, 8.6, 10.4, 12.2, 13.8):
        m.box("gold", (5.6, 8.2, z), (10.4, 9.4, z + 1.1))
    # 巨口长吻（上下颚）
    m.box("main", (5.0, 4.6, 0.4), (11.0, 7.4, 5.2)); m.box("belly", (5.6, 4.4, 0.2), (10.4, 5.2, 5.0))
    m.box("main", (5.0, 6.8, 0.2), (11.0, 8.8, 2.2)); m.box("dark", (5.8, 5.8, 0.6), (10.2, 7.4, 4.6))
    for x in (5.6, 6.8, 8.0, 9.2, 10.0):
        m.box("crown", (x, 6.2, 0.4), (x + 0.7, 7.2, 1.2)); m.box("crown", (x, 5.0, 0.4), (x + 0.7, 5.8, 1.2))
    m.box("glow", (7.4, 5.0, -0.4), (8.6, 6.2, 0.6))
    m.sym("eye", (6.0, 8.0, 2.2), (7.2, 8.9, 2.8))
    # 头顶金冠
    for x, h in [(6.2, 1.8), (7.4, 2.8), (8.6, 2.8), (9.8, 1.8)]:
        m.box("crown", (x - 0.5, 8.8, 3.2), (x + 0.5, 8.8 + h, 4.2))
    # 四肢与巨爪
    for (za, zb) in ((4.6, 6.6), (11.4, 13.6)):
        m.sym("main", (4.6, 0.0, za), (7.8, 5.4, zb)); m.sym("dark", (4.2, 0.0, za - 0.3), (8.2, 1.2, zb + 0.5))
        for k in range(3):
            m.sym("crown", (4.2 + k * 1.1, 0.8, za - 0.8), (5.0 + k * 1.1, 1.6, za + 0.2))
    # 长尾（带刃鳞）
    m.box("main", (6.4, 4.8, 14.2), (9.6, 7.2, 15.6), rot=((8.0, 6.0, 14.8), "x", 20))
    m.box("main", (6.8, 4.4, 15.4), (9.2, 6.4, 16.6), rot=((8.0, 5.4, 15.8), "x", 34))
    m.box("gold", (7.0, 6.4, 15.4), (9.0, 8.8, 16.2), rot=((8.0, 7.4, 15.8), "x", 30))
    return m


def sb_phoenix_tail_snake():
    m = Model("sb_phoenix_tail_snake", gui_rotation=(20, 215, 0), gui_scale=0.5)
    m.mat("main", "scale", "#c83a2a", "#ffb070"); m.mat("belly", "scale", "#f0d080", "#fff4c0")
    m.mat("dark", "dark", "#5a140e", "#a02a1a"); m.mat("feather", "feather", "#e05a2a", "#ffe080")
    m.mat("crest", "feather", "#ffd04a", "#fff8d0"); m.mat("glow", "glow", "#ffb03a", "#fff0c8")
    m.mat("eye", "eye", "#ffe04a", "#fffbd0"); m.mat("fang", "bone", "#f8f4e0", "#b0a888")
    # 盘身
    for i, (inset, y) in enumerate([(1.0, 0.2), (2.4, 2.0)]):
        m.box("main", (1.6 + inset, y, 3.6 + inset), (14.4 - inset, y + 1.8, 12.4 - inset))
        m.box("belly", (4.6 + inset, y + 0.1, 3.2 + inset), (11.4 - inset, y + 1.6, 3.9 + inset))
    m.box("main", (7.0, 3.8, 8.2), (9.6, 10.2, 10.6)); m.box("belly", (7.4, 4.0, 7.8), (9.2, 9.8, 8.5))
    m.box("main", (5.8, 9.6, 6.6), (10.6, 14.0, 10.4)); m.box("belly", (6.4, 9.8, 6.1), (10.0, 13.6, 6.8))
    # 蛇首与鸡冠
    m.box("main", (4.6, 13.6, 4.6), (11.4, 17.0, 9.0)); m.box("dark", (4.8, 13.6, 4.4), (11.2, 14.4, 8.4))
    m.sym("eye", (5.4, 15.2, 4.2), (6.7, 16.1, 4.8)); m.box("dark", (7.0, 14.0, 4.0), (9.0, 14.7, 4.6))
    m.sym("fang", (5.6, 13.2, 4.1), (6.2, 14.0, 4.7)); m.box("glow", (7.4, 13.3, 3.9), (8.6, 13.7, 4.5))
    for i, (x, h, ang) in enumerate([(6.2, 2.2, 26), (7.4, 3.0, 8), (8.2, 3.4, 0), (9.0, 3.0, -8), (10.2, 2.2, -26)]):
        m.box("crest" if i % 2 == 0 else "feather", (x - 0.55, 16.8, 6.0), (x + 0.55, 16.8 + h, 7.2), rot=((x, 16.8, 6.6), "z", ang))
    # 凤尾羽扇（后展）
    for i, (ang, tx, ty) in enumerate([(-56, 4.0, 10.0), (-38, 5.2, 12.0), (-20, 6.6, 13.2), (0, 8.0, 13.8), (20, 9.4, 13.2), (38, 10.8, 12.0), (56, 12.0, 10.0)]):
        m.box("feather", (tx - 0.9, ty, 12.8), (tx + 0.9, ty + 4.6, 14.2), rot=((tx, ty + 0.8, 13.5), "y", ang * 0.28))
        m.box("glow", (tx - 0.5, ty + 3.2, 13.8), (tx + 0.5, ty + 4.4, 14.4), rot=((tx, ty + 0.8, 13.5), "y", ang * 0.28))
    return m


def sb_xuanbing_snake_emperor():
    m = Model("sb_xuanbing_snake_emperor", gui_rotation=(20, 215, 0), gui_scale=0.5)
    m.mat("main", "scale", "#1a4a8a", "#5ac8ff"); m.mat("belly", "scale", "#b8e0f8", "#f0fbff")
    m.mat("dark", "dark", "#081a34", "#143a6a"); m.mat("ice", "crystal", "#4ac8ff", "#e8faff")
    m.mat("white", "ice", "#d8f4ff", "#ffffff"); m.mat("glow", "glow", "#7ae8ff", "#f8ffff")
    m.mat("eye", "eye", "#a8f4ff", "#ffffff"); m.mat("crown", "gem", "#5a8aff", "#e0f0ff")
    # 三圈盘身
    for i, (inset, y) in enumerate([(0.6, 0.2), (1.8, 1.9), (3.0, 3.6)]):
        m.box("main", (1.4 + inset, y, 3.4 + inset), (14.6 - inset, y + 1.8, 12.6 - inset))
        m.box("dark", (1.6 + inset, y + 1.8, 3.6 + inset), (14.4 - inset, y + 2.0, 12.4 - inset))
        m.box("belly", (4.4 + inset, y + 0.1, 3.0 + inset), (11.6 - inset, y + 1.6, 3.7 + inset))
    # 立颈与头
    m.box("main", (7.0, 5.0, 8.0), (9.6, 11.4, 10.6)); m.box("belly", (7.4, 5.2, 7.6), (9.2, 11.0, 8.3))
    m.box("main", (5.6, 10.8, 6.4), (10.8, 15.2, 10.4)); m.box("belly", (6.2, 11.0, 5.9), (10.2, 14.8, 6.6))
    m.box("main", (4.4, 14.8, 4.4), (11.6, 18.6, 9.2)); m.box("dark", (4.6, 14.8, 4.2), (11.4, 15.8, 8.6))
    m.sym("eye", (5.2, 16.4, 4.0), (6.7, 17.5, 4.7)); m.box("white", (7.0, 15.4, 3.8), (9.0, 16.2, 4.5))
    m.sym("ice", (5.4, 18.2, 5.0), (6.8, 21.4, 6.0)); m.sym("ice", (9.2, 18.2, 5.0), (10.6, 21.4, 6.0))
    m.box("crown", (7.0, 18.4, 5.2), (9.0, 22.0, 6.4)); m.box("glow", (7.6, 20.8, 5.0), (8.4, 22.6, 5.6))
    # 背脊冰晶
    for z, y in [(6.6, 15.2), (8.4, 16.4), (10.2, 14.6)]:
        m.box("ice", (7.4, y, z), (8.6, y + 2.2, z + 0.9))
    return m


# ====================================================================== 人形 NPC 构建器
def humanoid(key, pal, hair_style="short", robe=False, female=False, shoulder=False, cape=None,
             headgear="none", weapon="none", wings=None, beard=False, glasses=False):
    """pal: dict(skin, skin2, hair, hair2, top, top2, bottom, accent, metal, glow, eye, cape, wood, gem)"""
    m = Model(key, gui_rotation=(18, 210, 0), gui_scale=0.55)
    m.mat("skin", "skin", pal["skin"], pal.get("skin2", "#8a6a54"))
    m.mat("hair", pal.get("hair_style", "grain"), pal["hair"], pal.get("hair2", "#2a1a12"))
    m.mat("top", pal.get("top_style", "cloth"), pal["top"], pal.get("top2", "#2a2a34"))
    m.mat("bottom", pal.get("bottom_style", "cloth"), pal["bottom"], pal.get("bottom2", "#1a1a22"))
    m.mat("accent", "gold", pal["accent"], pal.get("accent2", "#ffe98a"))
    m.mat("metal", "metal", pal.get("metal", "#b8c0cc"), pal.get("metal2", "#f4f8ff"))
    m.mat("glow", "glow", pal.get("glow", "#ffd04a"), "#ffffff")
    m.mat("eye", "eye", pal.get("eye", "#3a4a6a"), pal.get("eye2", "#f0f4ff"))
    m.mat("boots", "grain", pal.get("boots", pal["bottom"]), pal.get("boots2", "#141418"))
    if cape:
        m.mat("cape", "cloth", cape, pal.get("cape2", "#1a1418"))
    if wings:
        m.mat("wing", "feather", pal.get("wing", "#f8f8ff"), pal.get("wing2", "#d0d8f0"))
    if weapon in ("sword", "blade", "hammer", "scythe"):
        m.mat("blade", "metal", pal.get("blade", "#d8e0ea"), "#ffffff")
        m.mat("hilt", "gold", pal.get("hilt", "#c89a2a"), "#ffe98a")
    if weapon in ("staff", "trident", "book", "scythe", "hammer"):
        m.mat("wood", "wood", pal.get("wood", "#6a4a2a"), "#2a1a0e")
    if weapon in ("trident", "book"):
        m.mat("gem", "gem", pal.get("gem", "#4ac8ff"), "#e8faff")
    w = 3.1 if female else 3.6      # 半身宽
    xl, xr = 8.0 - w, 8.0 + w
    # 腿与鞋
    m.sym("bottom", (xl + 0.4, 2.8, 6.4), (xl + 2.5, 11.0, 9.6))
    m.sym("boots", (xl + 0.3, 0.0, 5.8), (xl + 2.6, 3.0, 10.0))
    if female and robe:
        # 长裙：外层裙摆
        m.box("bottom", (xl - 0.4, 1.0, 5.4), (xr + 0.4, 11.2, 10.6))
        m.box("accent", (xl - 0.5, 1.0, 5.3), (xr + 0.5, 1.8, 10.7))
        m.box("top", (xl + 0.2, 6.0, 5.0), (xr - 0.2, 11.4, 6.0))
        m.box("accent", (7.0, 1.0, 5.0), (9.0, 10.6, 5.6))
    elif robe:
        # 男式长袍/大氅下摆
        m.box("top", (xl - 0.3, 2.2, 5.5), (xr + 0.3, 11.2, 10.5))
        m.box("accent", (xl - 0.4, 2.2, 5.4), (xr + 0.4, 3.0, 10.6))
        m.box("accent", (7.2, 2.6, 5.1), (8.8, 10.8, 5.7))
    # 躯干
    m.box("top", (xl + 0.2, 10.4, 6.0), (xr - 0.2, 18.6, 10.0))
    m.box("bottom" if not robe else "top", (xl + 0.4, 10.2, 5.9), (xr - 0.4, 11.6, 10.1))
    m.box("accent", (xl + 0.3, 10.3, 5.75), (xr - 0.3, 11.5, 6.2))
    m.box("accent", (7.2, 11.6, 5.8), (8.8, 18.2, 6.25))
    if female:
        m.box("top", (xl + 1.0, 16.2, 5.7), (xr - 1.0, 18.4, 6.2))
    # 肩甲与手臂
    if shoulder:
        m.sym("metal", (xl - 1.1, 16.8, 5.6), (xl + 0.8, 19.2, 10.4))
        m.sym("accent", (xl - 1.2, 16.6, 5.5), (xl + 0.8, 17.4, 10.5))
    m.sym("top", (xl - 1.0, 10.4, 6.2), (xl + 0.9, 18.2, 9.8))
    m.sym("accent", (xl - 1.05, 11.2, 6.0), (xl + 0.95, 12.0, 10.0))
    m.sym("skin", (xl - 0.9, 8.6, 6.4), (xl + 0.8, 10.6, 9.6))
    # 头与脖子
    m.box("skin", (6.7, 18.2, 6.6), (9.3, 19.8, 9.4))
    m.box("skin", (5.2, 19.6, 6.0), (10.8, 25.6, 10.0))
    m.box("skin", (6.2, 19.2, 5.6), (9.8, 20.0, 6.4))
    # 眼睛与眉
    m.sym("eye", (5.9, 22.2, 5.7), (7.2, 23.0, 6.05))
    m.sym("hair", (5.6, 23.4, 5.6), (7.4, 24.0, 6.0))
    m.box("skin", (7.6, 21.4, 5.3), (8.4, 22.2, 6.0))
    m.box("eye" if False else "skin", (6.6, 20.2, 5.7), (9.4, 20.7, 6.1))
    if beard:
        m.box("hair", (5.8, 18.0, 5.4), (10.2, 20.6, 6.5)); m.box("hair", (6.8, 16.4, 5.6), (9.2, 18.4, 6.6))
        m.box("hair", (6.2, 19.4, 5.3), (9.8, 20.0, 6.2))
    if glasses:
        m.sym("metal", (5.8, 22.3, 5.45), (7.3, 23.0, 5.7)); m.box("metal", (7.3, 22.6, 5.5), (8.7, 22.7, 5.7))
    # 发型
    if hair_style == "short":
        m.box("hair", (5.0, 24.4, 5.8), (11.0, 26.4, 10.4)); m.box("hair", (5.0, 21.6, 9.6), (11.0, 26.0, 10.6))
        m.sym("hair", (4.9, 22.6, 6.4), (5.4, 25.6, 9.8))
        m.box("hair", (5.6, 25.8, 4.8), (10.4, 27.2, 6.4), rot=((8.0, 26.0, 5.6), "x", 18))
    elif hair_style == "long":
        m.box("hair", (4.9, 24.2, 5.6), (11.1, 26.6, 10.5)); m.box("hair", (4.9, 13.0, 9.7), (11.1, 26.2, 11.2))
        m.sym("hair", (4.7, 18.0, 6.6), (5.4, 26.0, 10.2)); m.sym("hair", (4.9, 12.6, 9.6), (6.4, 19.0, 11.2))
        m.box("hair", (5.4, 24.4, 4.9), (8.4, 25.6, 6.0), rot=((6.9, 25.0, 5.4), "z", 14))
        m.box("hair", (7.6, 24.4, 4.9), (10.6, 25.6, 6.0), rot=((9.1, 25.0, 5.4), "z", -14))
    elif hair_style == "bun":
        m.box("hair", (5.0, 24.2, 5.8), (11.0, 26.4, 10.4)); m.box("hair", (6.2, 26.2, 6.6), (9.8, 29.2, 9.8))
        m.box("accent", (6.0, 26.2, 6.4), (10.0, 26.9, 10.0)); m.sym("hair", (4.9, 22.6, 6.6), (5.4, 25.8, 9.8))
        m.box("hair", (5.4, 13.6, 9.8), (10.6, 22.0, 10.9))
    elif hair_style == "spiky":
        m.box("hair", (5.0, 24.2, 5.8), (11.0, 26.2, 10.4))
        for i, (x, h, ang) in enumerate([(5.4, 2.6, 34), (6.8, 3.4, 16), (8.0, 3.8, 0), (9.2, 3.4, -16), (10.6, 2.6, -34)]):
            m.box("hair", (x - 0.6, 25.8, 6.2), (x + 0.6, 25.8 + h, 8.2), rot=((x, 25.8, 7.2), "z", ang))
    elif hair_style == "wild":
        m.box("hair", (4.8, 23.8, 5.6), (11.2, 26.6, 10.8))
        for i, (x, y, ang) in enumerate([(4.6, 25.4, 42), (5.8, 26.6, 24), (7.2, 27.2, 8), (8.8, 27.2, -8), (10.2, 26.6, -24), (11.4, 25.4, -42)]):
            m.box("hair", (x - 0.6, y, 6.0), (x + 0.6, y + 2.6, 8.4), rot=((x, y, 7.2), "z", ang))
        m.box("hair", (5.0, 20.0, 9.4), (11.0, 24.6, 11.0))
    # 披风
    if cape:
        m.box("cape", (xl - 0.6, 3.0, 10.0), (xr + 0.6, 18.8, 11.2))
        m.box("cape", (xl - 0.2, 9.0, 10.8), (xr + 0.2, 18.6, 12.2), rot=((8.0, 18.0, 11.0), "x", 8))
        m.box("accent", (xl - 0.7, 17.6, 10.0), (xr + 0.7, 18.8, 11.4))
    # 头饰
    if headgear == "pope":
        m.box("accent", (5.4, 25.6, 6.0), (10.6, 27.0, 10.0)); m.box("accent", (6.2, 27.0, 6.8), (9.8, 29.6, 9.4))
        m.box("accent", (7.2, 29.6, 7.4), (8.8, 31.4, 8.8)); m.box("glow", (7.4, 28.0, 6.4), (8.6, 29.0, 7.0))
        m.sym("accent", (5.0, 25.8, 7.0), (5.8, 28.2, 9.0))
    elif headgear == "crown":
        m.box("accent", (5.4, 25.4, 6.0), (10.6, 26.4, 10.0))
        for x, h in [(5.6, 2.0), (7.2, 2.8), (8.8, 2.8), (10.4, 2.0)]:
            m.box("accent", (x - 0.4, 26.4, 6.4), (x + 0.4, 26.4 + h, 7.6))
        m.box("glow", (7.4, 26.4, 5.8), (8.6, 27.6, 6.4))
    elif headgear == "tiara":
        m.box("accent", (5.6, 25.4, 5.9), (10.4, 26.2, 6.6)); m.box("glow", (7.4, 26.2, 5.7), (8.6, 27.4, 6.4))
    elif headgear == "bunny_ears":
        m.sym("hair", (6.0, 26.0, 6.6), (7.2, 31.8, 7.8), rot=((6.6, 26.0, 7.2), "z", 12))
        m.sym("glow", (6.3, 27.0, 6.3), (6.9, 31.0, 6.9), rot=((6.6, 26.0, 7.2), "z", 12))
    elif headgear == "cat_ears":
        m.sym("hair", (5.4, 25.6, 6.4), (6.8, 30.6, 8.0), rot=((6.1, 25.8, 7.2), "z", 18))
        m.sym("accent", (5.9, 26.0, 6.1), (6.7, 29.2, 6.6), rot=((6.1, 25.8, 7.2), "z", 18))
    elif headgear == "fox_ears":
        m.sym("hair", (5.2, 25.6, 6.4), (7.0, 31.2, 8.2), rot=((6.2, 25.8, 7.3), "z", 24))
        m.sym("accent", (5.8, 26.2, 6.1), (6.8, 29.4, 6.7), rot=((6.2, 25.8, 7.3), "z", 24))
    elif headgear == "helmet":
        m.box("metal", (5.0, 24.4, 5.8), (11.0, 26.8, 10.4)); m.box("metal", (5.2, 22.2, 5.4), (10.8, 25.2, 6.2))
        m.box("accent", (7.2, 25.2, 5.4), (8.8, 27.6, 6.2))
        m.sym("metal", (4.8, 24.4, 6.4), (5.4, 26.8, 10.0))
    elif headgear == "hat":
        m.box("top", (4.4, 25.4, 5.4), (11.6, 26.2, 10.6)); m.box("top", (5.8, 26.2, 6.4), (10.2, 28.8, 9.4))
        m.box("accent", (5.8, 26.2, 6.2), (10.2, 26.9, 9.6))
    elif headgear == "horns":
        m.sym("accent", (4.8, 24.8, 6.8), (6.0, 28.2, 8.0), rot=((5.4, 25.0, 7.4), "z", 26))
    # 背后装饰：天使六翼
    if wings == "six":
        for k, (ang, length, y) in enumerate([(26, 8.2, 19.6), (8, 9.6, 16.4), (-12, 8.8, 13.2)]):
            for side in (-1, 1):
                if side < 0:
                    m.box("wing", (8 - 0.8 - length, y, 10.3), (8 - 0.4, y + 2.8, 11.3), rot=((7.2, y + 1.4, 10.8), "z", -ang - 8 - k * 4))
                    m.box("accent", (8 - 1.0 - length, y + 1.0, 11.3), (8 - 1.2, y + 1.9, 11.6), rot=((7.2, y + 1.4, 10.8), "z", -ang - 8 - k * 4))
                else:
                    m.box("wing", (8.4, y, 10.3), (8.8 + length, y + 2.8, 11.3), rot=((8.8, y + 1.4, 10.8), "z", ang + 8 + k * 4))
                    m.box("accent", (8.6, y + 1.0, 11.3), (8.8 + length, y + 1.9, 11.6), rot=((8.8, y + 1.4, 10.8), "z", ang + 8 + k * 4))
        m.box("glow", (6.6, 25.8, 7.6), (9.4, 26.6, 8.6))
        m.box("glow", (7.2, 26.6, 7.8), (8.8, 27.8, 8.4))
    # 武器（右手 x≈12.8，即 xr+1 附近）
    hx = xr + 0.3
    if weapon == "sword":
        m.box("hilt", (hx, 8.2, 8.0), (hx + 1.0, 12.4, 9.0))
        m.box("accent", (hx - 0.8, 10.4, 7.6), (hx + 1.8, 11.2, 9.4))
        m.box("blade", (hx + 0.1, 12.4, 8.1), (hx + 0.9, 24.4, 8.9))
        m.box("blade", (hx + 0.3, 24.4, 8.2), (hx + 0.7, 26.0, 8.8))
    elif weapon == "blade":
        m.box("hilt", (hx, 9.8, 8.0), (hx + 0.9, 11.6, 8.9))
        m.box("blade", (hx - 0.4, 11.6, 7.8), (hx + 1.6, 18.8, 8.8), rot=((hx + 0.5, 11.6, 8.3), "z", -22))
        m.box("glow", (hx - 0.5, 16.2, 7.8), (hx + 1.2, 18.8, 8.6), rot=((hx + 0.5, 11.6, 8.3), "z", -22))
    elif weapon == "hammer":
        m.box("wood", (hx + 0.2, 6.0, 8.0), (hx + 1.0, 26.8, 9.0))
        m.box("metal", (hx - 2.0, 21.0, 6.2), (hx + 3.2, 26.4, 10.8))
        m.box("accent", (hx - 2.1, 23.0, 6.0), (hx + 3.3, 24.2, 11.0))
    elif weapon == "trident":
        m.box("wood", (hx + 0.2, 4.0, 8.0), (hx + 0.9, 25.0, 8.8))
        m.box("accent", (hx - 0.4, 24.8, 7.6), (hx + 1.5, 25.6, 9.2))
        for dx in (-0.7, 0.45, 1.6):
            m.box("gem", (hx + dx, 25.6, 7.9), (hx + dx + 0.4, 30.0, 8.7))
        m.box("gem", (hx + 0.35, 27.6, 7.9), (hx + 0.85, 28.2, 8.7))
    elif weapon == "staff":
        m.box("wood", (hx + 0.2, 3.2, 8.0), (hx + 0.9, 26.8, 8.8))
        m.box("accent", (hx - 0.5, 25.6, 7.5), (hx + 1.6, 27.6, 9.3))
        m.box("glow", (hx - 0.2, 27.6, 7.8), (hx + 1.3, 29.6, 9.0))
    elif weapon == "scythe":
        m.box("wood", (hx + 0.2, 5.0, 8.0), (hx + 0.9, 27.0, 8.8))
        m.box("blade", (hx - 6.0, 25.6, 7.8), (hx + 0.8, 27.0, 8.9), rot=((hx, 26.0, 8.3), "z", -12))
        m.box("glow", (hx - 5.6, 24.8, 7.8), (hx - 2.0, 26.0, 8.6), rot=((hx, 26.0, 8.3), "z", -12))
    elif weapon == "book":
        m.box("wood", (hx - 1.4, 12.6, 5.2), (hx + 1.0, 16.4, 6.6))
        m.box("gem", (hx - 1.2, 13.0, 4.9), (hx + 0.8, 16.0, 5.3))
        m.box("accent", (hx - 0.8, 13.4, 6.5), (hx + 0.4, 15.6, 6.8))
    return m


# ====================================================================== 23 位 NPC 配色与配置
NPC_DEFS = {
    7001: ("npc_bi_dong", dict(skin="#f0d8c8", hair="#3a2050", hair2="#1a0c28", top="#3a2060", top2="#20103a", bottom="#2a1848", accent="#e0b040", metal="#e0b040", glow="#b04aff", eye="#c84aff", cape="#2a1648"), dict(hair_style="long", robe=True, female=True, shoulder=True, cape="#2a1648", headgear="pope", weapon="staff")),
    7002: ("npc_tang_san", dict(skin="#f0d0b0", hair="#3a5a8a", hair2="#1a2a4a", top="#2a4a7a", top2="#16284a", bottom="#1a2a44", accent="#6ac8e0", metal="#c8d0d8", glow="#6ad8ff", eye="#3a6a9a"), dict(hair_style="short", robe=False, shoulder=False, cape=None, headgear="none", weapon="sword")),
    7003: ("npc_xiao_wu", dict(skin="#f8dcd0", hair="#6a4632", hair2="#301c12", top="#e86a8a", top2="#a83a5a", bottom="#f0a0b0", accent="#ffd0dc", metal="#ffe0e8", glow="#ff8ab0", eye="#7a3a4a"), dict(hair_style="bun", robe=True, female=True, shoulder=False, headgear="bunny_ears", weapon="none")),
    7004: ("npc_dai_mubai", dict(skin="#e8c8a8", hair="#e8e8f0", hair2="#9a9ab0", top="#e8e8f0", top2="#a8a8c0", bottom="#3a3a4a", accent="#e0b040", metal="#d8dce8", glow="#ffd84a", eye="#4a8ad8", cape="#d8d8e8"), dict(hair_style="spiky", robe=False, shoulder=True, cape="#d8d8e8", headgear="none", weapon="none")),
    7005: ("npc_zhu_zhuqing", dict(skin="#f0d4c4", hair="#1a1a22", hair2="#0a0a10", top="#24242e", top2="#101016", bottom="#181820", accent="#8a4ad0", metal="#9a9ab0", glow="#a86aff", eye="#c88aff"), dict(hair_style="long", robe=False, female=True, shoulder=False, cape=None, headgear="cat_ears", weapon="blade")),
    7006: ("npc_ning_rongrong", dict(skin="#f8dcd0", hair="#b88a6a", hair2="#6a4632", top="#f0e0f8", top2="#c8a8e0", bottom="#f8c8dc", accent="#ffd04a", metal="#ffe8a0", glow="#ff8ad8", eye="#6a5a9a"), dict(hair_style="long", robe=True, female=True, shoulder=False, headgear="tiara", weapon="staff")),
    7007: ("npc_oscar", dict(skin="#f0d0b0", hair="#7a5a3a", hair2="#3a2618", top="#f0f0f0", top2="#c8c8d8", bottom="#3a4a6a", accent="#4a8ad8", metal="#d0d8e0", glow="#8ad8ff", eye="#4a7a9a"), dict(hair_style="short", robe=False, shoulder=False, headgear="hat", weapon="book")),
    7008: ("npc_ma_hongjun", dict(skin="#f0c8a0", hair="#e04a2a", hair2="#7a1a0e", top="#c83a2a", top2="#6a1a14", bottom="#3a1a14", accent="#ffd04a", metal="#e0b040", glow="#ff8a2a", eye="#ffd84a"), dict(hair_style="spiky", robe=False, shoulder=True, headgear="none", weapon="none")),
    7009: ("npc_yu_xiaogang", dict(skin="#e8c8a8", hair="#5a4030", hair2="#2a1a10", top="#6a4a30", top2="#3a2618", bottom="#3a2a20", accent="#c89a4a", metal="#c8b080", glow="#ffe0a0", eye="#3a3a4a"), dict(hair_style="short", robe=True, shoulder=False, headgear="none", weapon="book", glasses=True)),
    7010: ("npc_tang_hao", dict(skin="#d8b090", hair="#1a1a22", hair2="#0a0a10", top="#3a3230", top2="#1a1614", bottom="#24201e", accent="#9a8a6a", metal="#6a6a70", glow="#ff8a2a", eye="#ffb04a", cape="#4a3a2e"), dict(hair_style="wild", robe=True, shoulder=True, cape="#4a3a2e", headgear="none", weapon="hammer")),
    7011: ("npc_bo_sai_xi", dict(skin="#f0d8cc", hair="#3a8ad0", hair2="#1a4a88", top="#1a5a9a", top2="#0e3460", bottom="#2a7ab8", accent="#ffd04a", metal="#ffe8a0", glow="#4ae0ff", eye="#4ac8ff", cape="#123a6a"), dict(hair_style="long", robe=True, female=True, shoulder=True, cape="#123a6a", headgear="crown", weapon="trident")),
    7012: ("npc_hu_liena", dict(skin="#f8d8c8", hair="#e09a4a", hair2="#8a4a1a", top="#c83a4a", top2="#6a1824", bottom="#f0a040", accent="#ffd04a", metal="#ffe0a0", glow="#ff8a5a", eye="#e0a04a"), dict(hair_style="long", robe=True, female=True, shoulder=False, headgear="fox_ears", weapon="blade")),
    7013: ("npc_xie_yue", dict(skin="#f0d4c0", hair="#d8d8e8", hair2="#7a7a98", top="#28385a", top2="#121c34", bottom="#1a2438", accent="#b8c8e8", metal="#c8d4e8", glow="#8ab8ff", eye="#8ab8ff"), dict(hair_style="long", robe=False, shoulder=True, headgear="none", weapon="blade")),
    7014: ("npc_yan", dict(skin="#f0c8a0", hair="#d83a2a", hair2="#6a140c", top="#8a2a1a", top2="#3a120c", bottom="#2e1a14", accent="#ffb02a", metal="#e0a030", glow="#ff6a1a", eye="#ffd04a"), dict(hair_style="spiky", robe=False, shoulder=True, headgear="horns", weapon="none")),
    7015: ("npc_qian_renxue", dict(skin="#f8e0d4", hair="#f0d070", hair2="#9a7a30", top="#f4f4ff", top2="#c8c8e8", bottom="#e8e8f8", accent="#ffd04a", metal="#fff0b0", glow="#fff4a0", eye="#e0b040", wing="#fbfbff", wing2="#d8e0f8"), dict(hair_style="long", robe=True, female=True, shoulder=True, headgear="tiara", wings="six", weapon="sword")),
    7016: ("npc_du_gu_bo", dict(skin="#d8c0a8", hair="#3a5a4a", hair2="#16261e", top="#2a4a3a", top2="#12241a", bottom="#1a2a22", accent="#7ac85a", metal="#8aa890", glow="#8aff6a", eye="#6ad85a", cape="#1e3a2c"), dict(hair_style="wild", robe=True, shoulder=False, cape="#1e3a2c", headgear="none", weapon="staff", beard=True)),
    7017: ("npc_chen_xin", dict(skin="#e8d0c0", hair="#e8e8f0", hair2="#a8a8b8", top="#e0e0ec", top2="#a8a8c0", bottom="#b8b8cc", accent="#6a8ad0", metal="#d8e0f0", glow="#a8d0ff", eye="#6a8ac8", cape="#d0d4e8"), dict(hair_style="long", robe=True, shoulder=False, cape="#d0d4e8", headgear="none", weapon="sword", beard=True)),
    7018: ("npc_gu_rong", dict(skin="#d0b498", hair="#4a3a2a", hair2="#241a10", top="#3a3a2a", top2="#1e1e14", bottom="#28241a", accent="#c8b890", metal="#e0d8c0", glow="#c8ffb0", eye="#9ac87a", cape="#2a2a1e"), dict(hair_style="short", robe=True, shoulder=True, cape="#2a2a1e", headgear="none", weapon="staff", beard=True)),
    7019: ("npc_tang_chen", dict(skin="#c8b0a0", hair="#d0d0d8", hair2="#7a7a88", top="#5a1a1a", top2="#2a0a0a", bottom="#1e1414", accent="#c02a2a", metal="#8a2a2a", glow="#ff3a2a", eye="#ff3a2a", cape="#3a0e0e"), dict(hair_style="wild", robe=True, shoulder=True, cape="#3a0e0e", headgear="crown", weapon="sword", beard=True)),
    7024: ("npc_shalu_guide", dict(skin="#d8c4b8", hair="#2a1a18", hair2="#140c0a", top="#5a1418", top2="#2a080a", bottom="#2a1414", accent="#b88a4a", metal="#8a7a6a", glow="#ff5a4a", eye="#c84a3a", cape="#3a0a0c"), dict(hair_style="short", robe=True, shoulder=False, cape="#3a0a0c", headgear="hat", weapon="none")),
    7025: ("npc_shalu_emcee", dict(skin="#e8e0d8", hair="#3a2a5a", hair2="#1a102c", top="#4a2a6a", top2="#24143a", bottom="#2a1a3a", accent="#e0b040", metal="#d8c070", glow="#c88aff", eye="#c8a0ff"), dict(hair_style="spiky", robe=False, shoulder=True, headgear="hat", weapon="staff")),
    7026: ("npc_shalu_broker", dict(skin="#d0b090", hair="#3a2a1a", hair2="#1a120a", top="#4a3a1a", top2="#241a0c", bottom="#2a2214", accent="#e0b040", metal="#c8a040", glow="#ffd04a", eye="#8a6a2a"), dict(hair_style="short", robe=True, shoulder=False, headgear="hat", weapon="none")),
}

# 三个杀戮竞技场对手
ARENA_DEFS = {
    6100: ("arena_t1", dict(skin="#b8a898", hair="#2a1a1a", top="#5a4a3a", top2="#2a2018", bottom="#3a2e24", accent="#8a6a4a", metal="#8a8070", glow="#ff5a3a", eye="#c84a2a"), dict(hair_style="wild", robe=False, shoulder=False, headgear="none", weapon="sword")),
    6101: ("arena_t2", dict(skin="#c0a898", hair="#1a1a22", top="#4a1a1a", top2="#1e0a0a", bottom="#241414", accent="#c89a3a", metal="#8a8a92", glow="#ff6a3a", eye="#ff7a4a"), dict(hair_style="short", robe=False, shoulder=True, headgear="helmet", weapon="sword", cape="#3a1010")),
    6102: ("arena_t3", dict(skin="#a89890", hair="#d8d0d8", top="#6a0e14", top2="#2a0608", bottom="#1a0a0c", accent="#ff3a2a", metal="#d8a020", glow="#ff2a2a", eye="#ff3a2a", cape="#3a0608"), dict(hair_style="wild", robe=True, shoulder=True, headgear="horns", weapon="scythe", cape="#3a0608")),
}


def build_all():
    """生成所有魂兽 / NPC / 竞技场对手模型，返回 {cmd: model_key} 映射。"""
    out = {}
    beasts = [
        (6000, sb_mandala_snake), (6001, sb_man_face_spider), (6002, sb_ghost_wolf), (6003, sb_phoenix_tail_snake),
        (6004, sb_earth_bear), (6005, sb_ice_snow_fox), (6006, sb_amethyst_wing_lion), (6007, sb_gale_wolf),
        (6008, sb_icefield_scorpion), (6009, sb_purple_thunder_eagle), (6010, sb_dark_gold_bear), (6011, sb_crypt_spider_empress),
        (6012, sb_polar_snow_ape), (6013, sb_soul_eater_flower), (6014, sb_golden_crocodile_king), (6015, sb_xuanbing_snake_emperor),
    ]
    for cmd, f in beasts:
        m = f()
        m.save()
        out[cmd] = m.key
    for cmd, (key, pal, opts) in ARENA_DEFS.items():
        m = humanoid(key, pal, **opts)
        m.save()
        out[cmd] = key
    for cmd, (key, pal, opts) in NPC_DEFS.items():
        m = humanoid(key, pal, **opts)
        m.save()
        out[cmd] = key
    return out


if __name__ == "__main__":
    mapping = build_all()
    print("entities built:", len(mapping))