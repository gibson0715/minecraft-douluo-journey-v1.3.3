# -*- coding: utf-8 -*-
"""v18：生成比比东 Boss 专属战斗模型 boss_bi_dong（CMD 4016）
紫金战甲 + 金冠 + 面甲 + 蛛皇背翼（4 对骨翼）—— 与剧情 NPC 的紫袍教皇 npc_bi_dong(4005) 区分开。"""
import json
import os
import random
from PIL import Image

RP = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay"
TEX = os.path.join(RP, "assets", "douluo", "textures", "item", "boss_bi_dong.png")
MODEL = os.path.join(RP, "assets", "douluo", "models", "item", "boss_bi_dong.json")
AMI = os.path.join(RP, "assets", "minecraft", "models", "item", "amethyst_shard.json")

# 调色板：A 暗紫黑 / B 主紫 / C 亮紫 / D 金 / E 亮金 / F 丁香紫 / G 白紫(眼、宝石)
PAL = {
    "A": (36, 20, 54),
    "B": (75, 42, 122),
    "C": (122, 72, 184),
    "D": (230, 196, 90),
    "E": (248, 229, 152),
    "F": (192, 143, 224),
    "G": (239, 232, 255),
}
TILES = {"A": (0, 0), "B": (8, 0), "C": (16, 0), "D": (24, 0), "E": (0, 8), "F": (8, 8), "G": (16, 8)}

# ---------- 1) 贴图 32x32：每个 8x8 色块 + 内描边 + 细碎高光 ----------
random.seed(20261221)
img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
px = img.load()
for k, (tx, ty) in TILES.items():
    r, g, b = PAL[k]
    for yy in range(8):
        for xx in range(8):
            rr, gg, bb = r, g, b
            d = 0.78 if (xx in (0, 7) or yy in (0, 7)) else 1.0
            j = random.randint(-10, 10)
            px[tx + xx, ty + yy] = (
                max(0, min(255, int(rr * d) + j)),
                max(0, min(255, int(gg * d) + j)),
                max(0, min(255, int(bb * d) + j)),
                255,
            )
# 金块加一条亮线
for xx in range(2, 6):
    px[24 + xx, 3] = PAL["E"] + (255,)
# 白紫块加瞳孔暗点
px[16 + 3, 8 + 3] = (170, 150, 220, 255)
px[16 + 4, 8 + 4] = (170, 150, 220, 255)
img.save(TEX)

# ---------- 2) 模型 ----------
def face(tile):
    tx, ty = TILES[tile]
    # 注意：Minecraft 模型 uv 空间固定为 16×16（与贴图分辨率无关）
    # 32×32 贴图上的 8px 色块 → uv 坐标除以 2：[tx/2, ty/2, tx/2+4, ty/2+4]
    uv = [tx / 2.0, ty / 2.0, tx / 2.0 + 4, ty / 2.0 + 4]
    return {d: {"uv": uv, "texture": "#0"} for d in ("north", "south", "east", "west", "up", "down")}


els = []


def el(fr, to, tile, rot=None):
    e = {"from": [round(v, 2) for v in fr], "to": [round(v, 2) for v in to], "faces": face(tile)}
    if rot:
        e["rotation"] = rot
    els.append(e)


# 腿/裙摆
el([5.2, 2.0, 5.2], [7.6, 9.0, 8.8], "A")
el([8.4, 2.0, 5.2], [10.8, 9.0, 8.8], "A")
el([4.6, 8.0, 4.4], [11.4, 15.6, 9.4], "B")          # 裙甲
el([3.8, 2.2, 4.0], [12.2, 8.2, 10.0], "C")           # 裙摆
el([3.6, 0.4, 4.2], [12.4, 2.4, 10.2], "D")           # 裙摆金边
el([7.2, 1.0, 3.4], [8.8, 10.5, 4.3], "D")            # 前垂带
# 躯干
el([5.2, 17.4, 4.6], [10.8, 24.4, 8.6], "B")          # 胸甲
el([5.0, 23.4, 4.4], [11.0, 25.0, 8.8], "D")          # 金领
el([4.9, 15.6, 4.4], [11.1, 17.6, 8.8], "D")          # 腰带
el([7.5, 18.4, 4.1], [8.5, 23.0, 4.7], "D")           # 蛛徽·竖
el([6.6, 20.3, 4.1], [9.4, 21.3, 4.7], "E")           # 蛛徽·横
# 肩甲 + 肩刺
el([1.8, 21.0, 4.8], [5.4, 25.4, 8.4], "D")
el([10.6, 21.0, 4.8], [14.2, 25.4, 8.4], "D")
el([0.8, 25.2, 6.2], [2.5, 27.3, 7.2], "C")
el([13.5, 25.2, 6.2], [15.2, 27.3, 7.2], "C")
# 手臂 / 手
el([2.4, 13.8, 5.2], [5.2, 21.0, 8.2], "A")
el([10.8, 13.8, 5.2], [13.6, 21.0, 8.2], "A")
el([2.2, 11.6, 5.0], [5.4, 13.9, 8.4], "F")
el([10.6, 11.6, 5.0], [13.8, 13.9, 8.4], "F")
# 头 / 面甲 / 眼缝 / 冠
el([5.6, 24.4, 4.4], [10.4, 29.8, 9.4], "B")
el([6.0, 24.8, 4.0], [10.0, 28.4, 4.5], "A")
el([6.3, 26.8, 3.8], [9.7, 27.4, 4.1], "G")
el([5.4, 29.0, 4.2], [10.6, 30.4, 9.6], "D")
el([7.3, 30.4, 4.6], [8.7, 32.0, 5.6], "E")
el([5.8, 30.4, 4.8], [6.8, 31.8, 5.6], "D")
el([9.2, 30.4, 4.8], [10.2, 31.8, 5.6], "D")
el([4.9, 26.5, 5.2], [5.6, 29.6, 6.4], "C")
el([10.4, 26.5, 5.2], [11.1, 29.6, 6.4], "C")
# 蛛皇背翼（4 对骨翼，左右对称）
def wing(side):
    s = side  # +1 右(x+), -1 左(x-)
    # 翼根（金脊）
    if s > 0:
        el([9.2, 17.2, 8.6], [12.0, 23.6, 9.2], "E")
    else:
        el([4.0, 17.2, 8.6], [6.8, 23.6, 9.2], "E")
    # 上刃
    rot = {"angle": -24 * s, "axis": "z", "origin": [8 + 2.8 * s, 22.2, 9.0]}
    if s > 0:
        el([10.8, 21.6, 8.6], [16.2, 22.8, 9.4], "C", rot)
    else:
        el([-0.2, 21.6, 8.6], [5.2, 22.8, 9.4], "C", rot)
    # 中刃
    rot = {"angle": -36 * s, "axis": "z", "origin": [8 + 2.8 * s, 19.6, 9.0]}
    if s > 0:
        el([10.8, 19.1, 8.7], [15.4, 20.1, 9.4], "B", rot)
    else:
        el([0.6, 19.1, 8.7], [5.2, 20.1, 9.4], "B", rot)
    # 下刃
    rot = {"angle": -44 * s, "axis": "z", "origin": [8 + 2.8 * s, 17.0, 9.0]}
    if s > 0:
        el([10.8, 16.6, 8.8], [14.2, 17.5, 9.4], "A", rot)
    else:
        el([1.8, 16.6, 8.8], [5.2, 17.5, 9.4], "A", rot)

wing(1)
wing(-1)
# 权杖（右手侧）
el([13.4, 2.0, 6.9], [14.1, 29.4, 7.5], "D")
el([12.6, 29.4, 6.3], [14.9, 31.6, 8.1], "C")
el([13.0, 31.4, 6.7], [14.5, 32.0, 7.7], "G")

model = {
    "textures": {"0": "douluo:item/boss_bi_dong", "particle": "douluo:item/boss_bi_dong"},
    "elements": els,
}
with open(MODEL, "w", encoding="utf-8") as f:
    json.dump(model, f, ensure_ascii=False, separators=(",", ":"))

# ---------- 3) amethyst_shard override: 4188 -> boss_bi_dong（4016 已废弃，避免抢占低编号）----------
with open(AMI, encoding="utf-8") as f:
    ami = json.load(f)
ovs = [o for o in ami["overrides"] if o["predicate"].get("custom_model_data") not in (4016, 4188)]
ovs.append({"predicate": {"custom_model_data": 4188}, "model": "douluo:item/boss_bi_dong"})
ovs.sort(key=lambda o: o["predicate"]["custom_model_data"])  # 必须升序：阈值匹配 + 靠后者优先
ami["overrides"] = ovs
with open(AMI, "w", encoding="utf-8") as f:
    json.dump(ami, f, ensure_ascii=False, separators=(",", ":"))
print("boss_bi_dong: elements", len(els), "overrides now", len(ovs))