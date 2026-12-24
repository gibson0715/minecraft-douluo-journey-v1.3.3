# -*- coding: utf-8 -*-
"""v1.3.0 唐门秘境：生成维度建筑、NPC、剧情对话、Boss 与作弊函数，并接入现有数据包。"""
import json
import math
import os
import random

ROOT = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay"
STORY = os.path.join(ROOT, "story")
TM = os.path.join(ROOT, "tangmen")
os.makedirs(TM, exist_ok=True)

YF = -17  # 顶面方块层，站立层 Y=-16
YS = -16


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def jd(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def tellraw(obj):
    return "tellraw @s " + jd(obj)


def click_btn(label, cmd, hover, color="aqua"):
    return {
        "text": label, "color": color, "bold": True, "italic": False,
        "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {cmd}"},
        "hoverEvent": {"action": "show_text", "contents": {"text": hover, "italic": False}},
    }


GIVE_LORE = {
    2201: ("金魂币", "gold", ["斗罗大陆通用货币，可在商人与工坊使用"]),
    2217: ("魂环结晶", "aqua", ["魂环凝聚的结晶，锻造与炼药的高级材料"]),
    2218: ("魂骨碎片", "gold", ["五枚可在唐门工坊锻造为百年魂骨匣"]),
    2220: ("仙草·绮罗郁金香", "light_purple", ["首次炼化：永久最大生命 +0.5", "之后可作炼药珍材"]),
    2301: ("唐门·袖箭匣", "green", ["右键射出袖箭，造成穿刺伤害"]),
    2302: ("唐门·暴雨梨花针", "dark_aqua", ["右键释放针雨，范围伤害并淬毒"]),
    2303: ("唐门·佛怒唐莲", "red", ["右键引爆唐莲，大范围高额伤害（不破坏方块）"]),
    2310: ("唐门绝学·紫极魔瞳", "dark_purple", ["右键研习：永久气运 +1.0，并常驻夜视"]),
    2311: ("唐门绝学·玄玉手", "dark_purple", ["右键研习：永久护甲韧性 +1.0、攻击伤害 +0.5"]),
    2312: ("唐门绝学·控鹤擒龙", "dark_purple", ["右键研习：永久击退抗性 +8%、移动速度 +1%"]),
    2320: ("唐门·秘境令", "yellow", ["右键传送至唐门秘境（不消耗）"]),
    2330: ("普通药草", "green", ["冰火两仪眼药园采集的炼药基础材料"]),
    2331: ("仙草·八角玄冰草", "aqua", ["首次炼化：永久护甲 +1"]),
    2332: ("仙草·烈火杏娇疏", "red", ["首次炼化：永久攻击伤害 +0.5"]),
    2333: ("仙草·水仙玉肌骨", "white", ["首次炼化：永久移动速度 +1.5%"]),
    2334: ("仙草·望穿秋水露", "dark_aqua", ["首次炼化：永久最大生命 +1"]),
    2335: ("冰火灵液", "aqua", ["冰火两仪眼凝聚的炼药核心材料"]),
    2336: ("冰火玉露丸", "gold", ["右键服用：回复生命并获再生、伤害吸收"]),
    2430: ("百年魂骨匣", "gold", ["右键开启：随机获得一块百年年份六部位魂骨"]),
    2431: ("千年魂骨匣", "gold", ["右键开启：随机获得一块千年年份六部位魂骨"]),
    2432: ("万年魂骨匣", "gold", ["右键开启：随机获得一块万年年份六部位魂骨"]),
    2433: ("十万年魂骨匣", "gold", ["右键开启：随机获得一块十万年年份六部位魂骨"]),
}


def give(cmd, count, target="@s"):
    name, color, lore = GIVE_LORE[cmd]
    name_json = jd({"text": name, "italic": False, "color": color}).replace('"', "'").replace("'", '"')
    # 上面会破坏 JSON 引号，改为手工构造单引号 SNBT JSON
    name_json = '{"text":"' + name + '","italic":false,"color":"' + color + '"}'
    lore_items = []
    for line in lore:
        lore_items.append('{"text":"' + line + '","italic":false,"color":"gray"}')
    lore_snbt = "[" + ",".join("'" + x + "'" for x in lore_items) + "]"
    return f"give {target} minecraft:snowball{{CustomModelData:{cmd},display:{{Name:'{name_json}',Lore:{lore_snbt}}}}} {count}"


def chat(text, color="white", bold=False):
    return tellraw({"text": text, "color": color, "bold": bold, "italic": False})


# ============================ 1. build_all ============================
class Builder:
    def __init__(self):
        self.lines = []

    def add(self, cmd):
        self.lines.append("execute in douluo:tangmen_realm run " + cmd)

    def fill(self, x1, y1, z1, x2, y2, z2, block):
        self.add(f"fill {x1} {y1} {z1} {x2} {y2} {z2} {block}")

    def set(self, x, y, z, block):
        self.add(f"setblock {x} {y} {z} {block}")

    def summon(self, nbt):
        self.add("summon " + nbt)


def build_all():
    rnd = random.Random(130)
    b = Builder()
    # 清理旧的装饰/展示实体（重复执行 build_all 时避免叠加）
    b.add("kill @e[type=minecraft:item_display,tag=dl_tm_decor]")
    b.add("kill @e[type=minecraft:text_display,tag=dl_tm_decor]")
    b.add("kill @e[type=minecraft:item_display,tag=dl_tm_model_tangmen_trial]")
    b.add("kill @e[type=minecraft:item_display,tag=dl_tm_model_garden_guardian]")
    b.add("kill @e[type=minecraft:marker,tag=dl_tm_anchor]")

    # ---------- 唐门遗址（中心 0,0） ----------
    b.fill(-34, YF, -34, 34, YF, 34, "minecraft:stone_bricks")
    # 风化斑驳地面
    for _ in range(280):
        x = rnd.randint(-34, 34)
        z = rnd.randint(-34, 34)
        blk = rnd.choice(["minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks", "minecraft:stone_bricks",
                          "minecraft:mossy_stone_bricks", "minecraft:andesite", "minecraft:tuff"])
        b.set(x, YF, z, blk)
    # 中轴与横向主路
    b.fill(-4, YF, -34, 4, YF, 34, "minecraft:polished_andesite")
    b.fill(-34, YF, -2, 34, YF, 2, "minecraft:polished_andesite")
    b.fill(-1, YF, 35, 1, YF, 35, "minecraft:chiseled_stone_bricks")
    # 主路镶边
    for z in range(-34, 35, 4):
        b.set(-5, YF, z, "minecraft:chiseled_stone_bricks")
        b.set(5, YF, z, "minecraft:chiseled_stone_bricks")
    for x in range(-34, 35, 4):
        b.set(x, YF, -3, "minecraft:chiseled_stone_bricks")
        b.set(x, YF, 3, "minecraft:chiseled_stone_bricks")

    # 外残墙：南 z=35（留正门 -5..5）
    def wall_line(points, y1, y2, style="ruin"):
        for (x, z) in points:
            for y in range(y1, y2 + 1):
                if style == "ruin":
                    blk = rnd.choices(["minecraft:stone_bricks", "minecraft:mossy_stone_bricks",
                                       "minecraft:cracked_stone_bricks", "minecraft:cobblestone"],
                                      weights=[5, 3, 2, 1])[0]
                elif style == "moss":
                    blk = rnd.choices(["minecraft:mossy_stone_bricks", "minecraft:stone_bricks",
                                       "minecraft:cracked_stone_bricks"], weights=[5, 3, 2])[0]
                else:
                    blk = "minecraft:stone_bricks"
                b.set(x, y, z, blk)

    for x in range(-35, 36):
        if -5 <= x <= 5:
            continue
        wall_line([(x, 35)], YS, -13)
        wall_line([(x, -35)], YS, -13)
    for z in range(-35, 36):
        if -32 <= z <= -28:
            continue
        wall_line([(-35, z)], YS, -13)
    for z in range(-35, 36):
        if -2 <= z <= 2:
            continue
        wall_line([(35, z)], YS, -13)
    # 残墙顶部垛口（部分缺失）
    for x in range(-35, 36, 3):
        if -5 <= x <= 5:
            continue
        for z in (35, -35):
            if rnd.random() < 0.65:
                b.set(x, -12, z, rnd.choice(["minecraft:stone_brick_wall", "minecraft:mossy_stone_brick_wall"]))
    for z in range(-35, 36, 3):
        if (-32 <= z <= -28) or (-2 <= z <= 2):
            continue
        for x in (-35, 35):
            if rnd.random() < 0.65:
                b.set(x, -12, z, rnd.choice(["minecraft:stone_brick_wall", "minecraft:mossy_stone_brick_wall"]))

    # 南正门牌楼
    for z in (35,):
        for x in (-6, 6):
            b.fill(x, YS, z, x, -10, z, "minecraft:stone_bricks")
            b.set(x, -9, z, "minecraft:chiseled_stone_bricks")
        b.fill(-7, -9, z, 7, -9, z, "minecraft:dark_oak_log")
        b.fill(-7, -8, z, 7, -8, z, "minecraft:dark_oak_slab[type=bottom]")
        b.set(-6, -8, z, "minecraft:sea_lantern")
        b.set(6, -8, z, "minecraft:sea_lantern")
        b.set(-3, -10, z + 1, "minecraft:lantern[hanging=true]")
        b.set(3, -10, z + 1, "minecraft:lantern[hanging=true]")
    # 西侧通往试炼场的门洞牌楼
    for z in (-33, -27):
        b.fill(-35, YS, z, -35, -10, z, "minecraft:dark_oak_log")
        b.set(-35, -9, z, "minecraft:chiseled_stone_bricks")
    b.fill(-35, -9, -34, -35, -9, -26, "minecraft:dark_oak_log")
    b.set(-35, -8, -33, "minecraft:sea_lantern")
    b.set(-35, -8, -27, "minecraft:sea_lantern")
    # 东侧装饰门洞
    for z in (-3, 3):
        b.fill(35, YS, z, 35, -11, z, "minecraft:stone_bricks")
        b.set(35, -10, z, "minecraft:chiseled_stone_bricks")
    b.fill(35, -10, -2, 35, -10, 2, "minecraft:dark_oak_log")

    # 唐门大堂（z -34..-18）
    b.fill(-18, YF, -34, 18, YF, -18, "minecraft:polished_andesite")
    # 墙体
    b.fill(-18, YS, -34, -18, -9, -18, "minecraft:stone_bricks")
    b.fill(18, YS, -34, 18, -9, -18, "minecraft:stone_bricks")
    b.fill(-18, YS, -34, 18, -9, -34, "minecraft:stone_bricks")
    b.fill(-18, YS, -18, -7, -9, -18, "minecraft:stone_bricks")
    b.fill(7, YS, -18, 18, -9, -18, "minecraft:stone_bricks")
    # 墙体石柱与木柱
    for (x, z) in [(-18, -34), (18, -34), (-18, -18), (18, -18), (-18, -26), (18, -26), (-6, -18), (6, -18), (-10, -26), (10, -26)]:
        b.fill(x, YS, z, x, -9, z, "minecraft:dark_oak_log")
    for (x, z) in [(-10, -26), (10, -26)]:
        b.set(x, -8, z, "minecraft:chiseled_stone_bricks")
    # 屋顶
    b.fill(-20, -8, -36, 20, -8, -16, "minecraft:dark_oak_planks")
    for x in range(-20, 21):
        b.set(x, -8, -36, "minecraft:dark_oak_slab[type=bottom]")
        b.set(x, -8, -16, "minecraft:dark_oak_slab[type=bottom]")
    for z in range(-36, -15):
        b.set(-20, -8, z, "minecraft:dark_oak_slab[type=bottom]")
        b.set(20, -8, z, "minecraft:dark_oak_slab[type=bottom]")
    # 屋脊
    b.fill(-1, -7, -36, 1, -7, -16, "minecraft:dark_oak_log")
    # 门面红绸金饰
    for x in (-8, 8):
        b.fill(x, YS, -18, x, -13, -18, "minecraft:red_wool")
        b.set(x, -12, -18, "minecraft:gold_block")
    # 灯笼
    for (x, z) in [(-10, -22), (10, -22), (-12, -17), (12, -17)]:
        b.set(x, -9, z, "minecraft:lantern[hanging=true]")
    # 后殿高台（y=-16 一层，顶面 -15）
    b.fill(-6, -16, -33, 6, -16, -28, "minecraft:stone_bricks")
    b.fill(-5, -16, -31, 5, -16, -30, "minecraft:polished_andesite")
    b.fill(-4, -16, -27, 4, -16, -27, "minecraft:stone_brick_stairs[facing=north]")
    # 红毯
    b.fill(-1, -16, -26, 1, -16, -3, "minecraft:red_carpet")
    b.fill(-1, -15, -30, 1, -15, -29, "minecraft:red_carpet")
    # 香案与供台
    b.set(0, -15, -30, "minecraft:gold_block")
    b.set(-4, -15, -31, "minecraft:chiseled_quartz_block")
    b.set(4, -15, -31, "minecraft:chiseled_quartz_block")
    b.set(0, -14, -33, "minecraft:sea_lantern")
    b.set(-3, -13, -33, "minecraft:lantern[hanging=false]")
    b.set(3, -13, -33, "minecraft:lantern[hanging=false]")
    # 唐门牌匾（文字展示）
    hall_text = '{"text":"唐  门","color":"gold","bold":true}'
    b.summon(f'minecraft:text_display 0 -12.2 -17.2 {{Tags:["dl_tm_decor"],text:\'{hall_text}\',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}}')
    hall_text2 = '{"text":"唐 门 遗 址","color":"yellow","bold":true}'
    b.summon(f'minecraft:text_display 0 -8.6 35.8 {{Tags:["dl_tm_decor"],text:\'{hall_text2}\',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}}')
    # 供台暗器展示
    for (x, cmd) in [(-3, 2302), (3, 2301)]:
        nbt_item = '{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:%d}}' % cmd
        b.summon(f'minecraft:item_display {x} -14.25 -31 {{Tags:["dl_tm_decor"],item:{nbt_item},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.2f,1.2f,1.2f]}},view_range:32.0f}}')
    # 院内残柱
    for (x, z, h) in [(-24, -12, 4), (-24, 10, 3), (24, -12, 5), (24, 10, 3), (-26, 24, 4), (26, 24, 5), (-18, 28, 2), (18, 28, 3)]:
        b.set(x, YS, z, "minecraft:chiseled_stone_bricks")
        for y in range(YS - 1, YS - 1 + h - 1):
            b.set(x, y, z, rnd.choice(["minecraft:stone_bricks", "minecraft:mossy_stone_bricks", "minecraft:cracked_stone_bricks"]))
        b.set(x, YS - 1 + h - 1, z, rnd.choice(["minecraft:stone_brick_wall", "minecraft:mossy_stone_brick_wall"]))
    # 演武木桩
    for (x, z) in [(-12, 20), (12, 20)]:
        b.set(x, YS, z, "minecraft:oak_fence")
        b.set(x, YS + 1, z, "minecraft:target")
    # 唐门旗杆（红绸）
    for (x, z) in [(-12, 10), (12, 10), (-12, -8), (12, -8)]:
        b.fill(x, YS, z, x, -13, z, "minecraft:stone_brick_wall")
        b.set(x, -12, z, "minecraft:red_wool")
        b.set(x, -11, z, "minecraft:gold_block")
    # 杂物木桶
    for (x, z) in [(22, 20), (23, 20), (22, 21), (-22, 22), (-23, 22)]:
        b.set(x, YS, z, "minecraft:barrel")

    # ---------- 西侧通路与唐门试炼场（中心 -56,-56） ----------
    b.fill(-40, YF, -32, -35, YF, -28, "minecraft:stone_bricks")
    b.fill(-40, YF, -56, -36, YF, -28, "minecraft:cobblestone")
    b.fill(-39, YF, -56, -37, YF, -28, "minecraft:stone_bricks")
    b.fill(-40, YF, -58, -36, YF, -54, "minecraft:stone_bricks")
    for z in (-34, -42, -50):
        b.set(-41, YS, z, "minecraft:stone_brick_wall")
        b.set(-41, YS + 1, z, "minecraft:stone_brick_wall")
        b.set(-41, YS + 2, z, "minecraft:lantern[hanging=false]")
    cx, cz = -56, -56
    for dz in range(-18, 19):
        half = int(math.floor(math.sqrt(18 * 18 - dz * dz)))
        for dx in range(-half, half + 1):
            r = math.sqrt(dx * dx + dz * dz)
            if r <= 2.2:
                blk = "minecraft:polished_blackstone_bricks"
            elif r <= 4.2:
                blk = "minecraft:gilded_blackstone"
            elif r <= 6.2:
                blk = "minecraft:chiseled_polished_blackstone"
            elif r <= 14.2:
                blk = "minecraft:polished_blackstone_bricks" if rnd.random() < 0.13 else "minecraft:polished_blackstone"
            else:
                blk = "minecraft:polished_blackstone_bricks"
            b.set(cx + dx, YF, cz + dz, blk)
    # 环形围墙（V1.3.0：60 格高斗兽场式，y=-16..43；东侧留门，轮廓与旧版一致 18.0<=r<=19.6）
    def _is_pilaster(dx, dz):
        ang = math.atan2(dz, dx)
        for k in range(8):
            a = k * math.pi / 4
            d = (ang - a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.075:
                return True
        return False
    for dx in range(-20, 21):
        for dz in range(-20, 21):
            r = math.sqrt(dx * dx + dz * dz)
            if not (18.0 <= r <= 19.6):
                continue
            x, z = cx + dx, cz + dz
            if dx > 0 and abs(dz) <= 2:
                # 东门：dz=±2 为整高门框立柱；中间 3 格只留 y=-12 以上门楣，下方 4 格为门洞
                if abs(dz) == 2:
                    b.fill(x, YS, z, x, 43, z, "minecraft:chiseled_polished_blackstone")
                else:
                    b.fill(x, -12, z, x, 43, z, "minecraft:polished_blackstone_bricks")
                    b.set(x, -12, z, "minecraft:gilded_blackstone")
                continue
            base = "minecraft:polished_blackstone" if (dx + dz) % 5 == 0 else "minecraft:polished_blackstone_bricks"
            b.fill(x, YS, z, x, -11, z, base)                              # 墙基 6 层（-16..-11，保留原纹理规则）
            b.fill(x, -10, z, x, -10, z, "minecraft:gilded_blackstone")   # 鎏金腰线
            if _is_pilaster(dx, dz):
                b.fill(x, -9, z, x, 43, z, "minecraft:chiseled_polished_blackstone")   # 8 方位壁柱
                continue
            b.fill(x, -9, z, x, 6, z, base)
            b.set(x, 7, z, "minecraft:chiseled_polished_blackstone")
            b.fill(x, 8, z, x, 20, z, base)
            b.set(x, 21, z, "minecraft:gilded_blackstone")
            b.fill(x, 22, z, x, 34, z, base)
            b.set(x, 35, z, "minecraft:chiseled_polished_blackstone")
            b.fill(x, 36, z, x, 42, z, "minecraft:polished_blackstone")
            b.set(x, 43, z, "minecraft:chiseled_polished_blackstone" if (abs(dx) + abs(dz)) % 2 == 0 else "minecraft:polished_blackstone")
    # 试炼场四角灯柱（加高灯柱，海晶灯在顶）
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = cx + sx * 9, cz + sz * 9
            b.fill(px, YS, pz, px, 0, pz, "minecraft:chiseled_polished_blackstone")
            b.set(px, 1, pz, "minecraft:gilded_blackstone")
            b.set(px, 2, pz, "minecraft:sea_lantern")
    # 试炼场东门双塔与文字
    for z in (-59, -53):
        b.fill(-37, YS, z, -37, 2, z, "minecraft:polished_blackstone")
        b.fill(-37, 3, z, -37, 4, z, "minecraft:chiseled_polished_blackstone")
        b.set(-37, 5, z, "minecraft:gilded_blackstone")
        b.set(-37, 6, z, "minecraft:sea_lantern")
    arena_text = '{"text":"唐 门 试 炼 场","color":"gold","bold":true}'
    b.summon(f'minecraft:text_display -35.3 -11.4 -56 {{Tags:["dl_tm_decor"],text:\'{arena_text}\',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}}')

# ---------- 冰火两仪眼药园（中心 56,56，范围 32..80，49×49 开阔庭院） ----------
    b.fill(33, YF, 33, 79, YF, 79, "minecraft:grass_block")
    # 外墙 + 立柱（V1.3.0：60 格高斗兽场式城墙，y=-16..43；轮廓 32..80 不变，西门 3 格宽）
    def garden_blk(x, z):
        if x <= 56 and z <= 56:
            return "minecraft:mossy_stone_bricks" if (x + z) % 3 else "minecraft:stone_bricks"
        elif x >= 60 and z >= 60:
            return "minecraft:red_nether_bricks" if (x + z) % 3 else "minecraft:polished_blackstone_bricks"
        else:
            return "minecraft:stone_bricks" if (x + z) % 2 else "minecraft:mossy_stone_bricks"

    garden_perim = []
    for i in range(32, 81):
        for (x, z) in [(i, 32), (i, 80), (32, i), (80, i)]:
            if (x, z) not in garden_perim:
                garden_perim.append((x, z))
    for (x, z) in garden_perim:
        blk = garden_blk(x, z)
        if x == 32 and 55 <= z <= 57:
            # 西门门洞：下方 8 格留空，y=-8 以上续墙（与牌楼横梁 y=-8 衔接）
            b.fill(x, -8, z, x, 43, z, blk)
            continue
        b.fill(x, YS, z, x, -13, z, blk)                       # 墙基 4 层（保留原配色）
        b.set(x, -12, z, "minecraft:gilded_blackstone")        # 鎏金腰线（-12 原为墙顶，抬升后改为腰线）
        b.fill(x, -11, z, x, 6, z, blk)
        b.set(x, 7, z, "minecraft:chiseled_polished_blackstone")
        b.fill(x, 8, z, x, 20, z, blk)
        b.set(x, 21, z, "minecraft:gilded_blackstone")
        b.fill(x, 22, z, x, 34, z, blk)
        b.set(x, 35, z, "minecraft:chiseled_polished_blackstone")
        b.fill(x, 36, z, x, 42, z, "minecraft:polished_blackstone")
        b.set(x, 43, z, "minecraft:chiseled_polished_blackstone" if (x + z) % 2 == 0 else "minecraft:polished_blackstone")
    # 壁柱（每 8 格一根，整高 60 格 + 海晶灯点缀）
    for p in range(32, 81, 8):
        for (x, z) in [(p, 32), (p, 80), (32, p), (80, p)]:
            if x == 32 and 53 <= z <= 59:
                continue
            col = "minecraft:polished_blackstone" if x >= 56 and z >= 56 else "minecraft:dark_oak_log"
            b.fill(x, YS, z, x, 43, z, col)
            for yy in (-9, 7, 21, 35):
                b.set(x, yy, z, "minecraft:sea_lantern" if (x + z) % 16 else "minecraft:glowstone")
    # 四角角楼（3×3、整高 60 格、鎏金腰线）
    for (tx, tz) in [(32, 32), (32, 80), (80, 32), (80, 80)]:
        for ax in range(tx - 1, tx + 2):
            for az in range(tz - 1, tz + 2):
                edge = (ax == tx - 1 or ax == tx + 1 or az == tz - 1 or az == tz + 1)
                b.fill(ax, YS, az, ax, 42, az, "minecraft:chiseled_polished_blackstone" if edge else "minecraft:polished_blackstone_bricks")
                b.set(ax, 43, az, "minecraft:polished_blackstone")
        for yy in (-12, 7, 21, 35):
            for ax in range(tx - 1, tx + 2):
                for az in range(tz - 1, tz + 2):
                    if ax == tx - 1 or ax == tx + 1 or az == tz - 1 or az == tz + 1:
                        b.set(ax, yy, az, "minecraft:gilded_blackstone")
    # 药园西门牌楼（加高门柱 + 上下横梁）
    for z in (54, 58):
        b.fill(32, YS, z, 32, 5, z, "minecraft:dark_oak_log")
        b.set(32, 6, z, "minecraft:chiseled_polished_blackstone")
        b.set(32, 7, z, "minecraft:sea_lantern")
    b.fill(32, -8, 53, 32, -8, 59, "minecraft:dark_oak_planks")
    b.fill(32, 5, 53, 32, 5, 59, "minecraft:dark_oak_planks")
    b.fill(32, 6, 53, 32, 6, 59, "minecraft:chiseled_polished_blackstone")
    garden_text = '{"text":"冰 火 两 仪 眼","color":"aqua","bold":true}'
    b.summon(f'minecraft:text_display 31.4 -7.0 56 {{Tags:["dl_tm_decor"],text:\'{garden_text}\',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}}')

    # 冰火泉眼（中心 56,56，半径 9）
    for dx in range(-10, 11):
        for dz in range(-10, 11):
            r = math.sqrt(dx * dx + dz * dz)
            x, z = 56 + dx, 56 + dz
            if r <= 9.0:
                if dx < 0:
                    b.set(x, YF, z, "minecraft:water")
                elif dx > 0:
                    pattern = (dx * 3 + dz * 5) % 7
                    blk = ["minecraft:orange_concrete", "minecraft:red_concrete", "minecraft:yellow_concrete",
                           "minecraft:magma_block", "minecraft:shroomlight", "minecraft:orange_concrete",
                           "minecraft:honey_block"][pattern]
                    b.set(x, YF, z, blk)
                else:
                    b.set(x, YF, z, "minecraft:sea_lantern" if dz % 2 == 0 else "minecraft:polished_diorite")
            elif r <= 10.3:
                if dx < 0:
                    blk = rnd.choice(["minecraft:packed_ice", "minecraft:blue_ice", "minecraft:ice",
                                      "minecraft:snow_block", "minecraft:packed_ice"])
                elif dx > 0:
                    blk = rnd.choice(["minecraft:magma_block", "minecraft:glowstone", "minecraft:red_nether_bricks",
                                      "minecraft:shroomlight", "minecraft:blackstone"])
                else:
                    blk = "minecraft:polished_diorite" if dz % 2 else "minecraft:sea_lantern"
                b.set(x, YF, z, blk)

    # 四角药圃与展示仙草（远离泉眼，外圈留出足够走位空间）
    def patch(x1, z1, x2, z2, blocks, flowers):
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                b.set(x, YF, z, rnd.choice(blocks))
                if rnd.random() < 0.16:
                    b.set(x, YS, z, rnd.choice(flowers))

    patch(35, 35, 42, 42, ["minecraft:snow_block", "minecraft:packed_ice", "minecraft:grass_block", "minecraft:ice"],
          ["minecraft:blue_orchid", "minecraft:cornflower", "minecraft:lily_of_the_valley"])
    patch(70, 35, 77, 42, ["minecraft:crimson_nylium", "minecraft:netherrack", "minecraft:blackstone", "minecraft:grass_block"],
          ["minecraft:crimson_roots", "minecraft:orange_tulip", "minecraft:poppy"])
    patch(35, 70, 42, 77, ["minecraft:grass_block", "minecraft:prismarine", "minecraft:dark_prismarine", "minecraft:oak_leaves"],
          ["minecraft:blue_orchid", "minecraft:lily_of_the_valley", "minecraft:cornflower"])
    patch(70, 70, 77, 77, ["minecraft:grass_block", "minecraft:yellow_concrete", "minecraft:glowstone", "minecraft:honey_block"],
          ["minecraft:dandelion", "minecraft:orange_tulip", "minecraft:poppy"])

    for (px, pz, ped, cmd) in [(38, 38, "minecraft:packed_ice", 2331), (74, 38, "minecraft:red_nether_bricks", 2332),
                               (38, 74, "minecraft:prismarine_bricks", 2333), (74, 74, "minecraft:gold_block", 2334),
                               (68, 45, "minecraft:chiseled_quartz_block", 2220)]:
        b.set(px, YS, pz, ped)
        nbt_item = '{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:%d}}' % cmd
        b.summon(f'minecraft:item_display {px + 0.5} -14.55 {pz + 0.5} {{Tags:["dl_tm_decor"],item:{nbt_item},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.25f,1.25f,1.25f]}},view_range:32.0f}}')
    # 普通药草展示（西南侧空地）
    b.set(44, YS, 68, "minecraft:mossy_stone_bricks")
    b.summon('minecraft:item_display 44.5 -14.55 68.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2330}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.1f,1.1f,1.1f]},view_range:32.0f}')

    # 独孤博草庐药亭（东侧 x 69..78, z 48..59）
    b.fill(69, YF, 48, 78, YF, 59, "minecraft:dark_oak_planks")
    for (x, z) in [(69, 48), (78, 48), (69, 59), (78, 59), (73, 48), (73, 59)]:
        b.fill(x, YS, z, x, -11, z, "minecraft:dark_oak_log")
    b.fill(68, -10, 47, 79, -10, 60, "minecraft:dark_oak_planks")
    for x in range(68, 80):
        b.set(x, -10, 47, "minecraft:dark_oak_slab[type=bottom]")
        b.set(x, -10, 60, "minecraft:dark_oak_slab[type=bottom]")
    for z in range(47, 61):
        b.set(68, -10, z, "minecraft:dark_oak_slab[type=bottom]")
        b.set(79, -10, z, "minecraft:dark_oak_slab[type=bottom]")
    b.set(72, YS, 52, "minecraft:brewing_stand")
    b.set(73, YS, 52, "minecraft:barrel")
    b.set(74, YS, 52, "minecraft:cauldron")
    b.set(75, YS, 52, "minecraft:crafting_table")
    b.set(71, YS, 56, "minecraft:lantern")
    b.set(74, YS, 56, "minecraft:oak_slab[type=top]")
    b.set(74, YS + 1, 56, "minecraft:flower_pot")
    b.set(75, YS + 1, 56, "minecraft:flower_pot")
    # 药园外圈花架（东墙内侧）
    for z in range(42, 62, 5):
        if 48 <= z <= 59:
            continue
        b.fill(78, YS, z, 78, -12, z, "minecraft:dark_oak_log")
        b.set(78, -13, z, "minecraft:oak_leaves")

    # ---------- 外围森林与山石（不覆盖建筑区） ----------
    def protected(x, z):
        if -43 <= x <= 43 and -43 <= z <= 43:
            return True
        if (x + 56) ** 2 + (z + 56) ** 2 <= 25 ** 2:
            return True
        if -44 <= x <= -34 and -60 <= z <= -26:
            return True
        if 28 <= x <= 84 and 28 <= z <= 84:
            return True
        return False

    trees = []
    def try_tree():
        for _ in range(30):
            x = rnd.randint(-78, 92)
            z = rnd.randint(-78, 92)
            if protected(x, z):
                continue
            if any((x - tx) ** 2 + (z - tz) ** 2 < 36 for (tx, tz) in trees):
                continue
            trees.append((x, z))
            kind = rnd.choice(["oak", "spruce", "dark_oak", "birch"])
            h = rnd.randint(5, 7)
            if kind == "oak":
                log, leaf = "minecraft:oak_log", "minecraft:oak_leaves[persistent=true]"
            elif kind == "birch":
                log, leaf = "minecraft:birch_log", "minecraft:birch_leaves[persistent=true]"
            elif kind == "dark_oak":
                log, leaf = "minecraft:dark_oak_log", "minecraft:dark_oak_leaves[persistent=true]"
            else:
                log, leaf = "minecraft:spruce_log", "minecraft:spruce_leaves[persistent=true]"
            for y in range(YS, YS + h):
                b.set(x, y, z, log)
            # 树冠
            top = YS + h
            for dy in range(-2, 2):
                rad = 2 if dy < 0 else 1
                for dx in range(-rad, rad + 1):
                    for dz in range(-rad, rad + 1):
                        if abs(dx) == rad and abs(dz) == rad and rnd.random() < 0.55:
                            continue
                        b.set(x + dx, top + dy, z + dz, leaf)
            b.set(x, top + 2, z, leaf)
            return
    for _ in range(95):
        try_tree()

    for _ in range(28):
        bx = rnd.randint(-76, 90)
        bz = rnd.randint(-76, 90)
        if protected(bx, bz):
            continue
        rad = rnd.choice([1, 2, 2])
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                if dx * dx + dz * dz <= rad * rad:
                    b.set(bx + dx, YF, bz + dz, rnd.choice(["minecraft:mossy_cobblestone", "minecraft:cobblestone", "minecraft:stone", "minecraft:mossy_cobblestone"]))
                    if rnd.random() < 0.55:
                        b.set(bx + dx, YS, bz + dz, rnd.choice(["minecraft:mossy_cobblestone", "minecraft:cobblestone"]))
                    if rad == 2 and rnd.random() < 0.25:
                        b.set(bx + dx, YS + 1, bz + dz, "minecraft:mossy_cobblestone")

    out = ["# v1.3.0 唐门秘境建筑（自动生成：唐门遗址 / 唐门试炼场 / 冰火两仪眼药园 / 外围森林）"]
    out.extend(b.lines)
    return out


# ============================ 2. NPC ensure ============================
def ensure_npc(key, dim, x, y, z, model_cmd, name_json, label):
    tags_marker = f"dl_story_{key}"
    tags_model = f"dl_story_model_{key}"
    tags_name = f"dl_story_name_{key}"
    keep = f"dl_keep_v130_{key}"
    L = []
    pre = f"execute in {dim}"
    for etype, tag, dist in [("minecraft:marker", tags_marker, 10), ("minecraft:item_display", tags_model, 24), ("minecraft:text_display", tags_name, 24)]:
        L.append(f"{pre} positioned {x} {y} {z} as @e[type={etype},tag={tag},sort=nearest,limit=1] run tag @s add {keep}")
        L.append(f"{pre} run kill @e[type={etype},tag={tag},tag=!{keep}]")
        L.append(f"{pre} run tag @e[type={etype},tag={keep},tag={tag}] remove {keep}")
    L.append(f"{pre} positioned {x} {y} {z} unless entity @e[type=minecraft:marker,tag={tags_marker},tag=dl_v130,distance=..10] run summon minecraft:marker {x} {y} {z} {{Tags:[\"dl_story_npc\",\"{tags_marker}\",\"dl_v130\"]}}")
    L.append(f"{pre} positioned {x} {y} {z} unless entity @e[type=minecraft:item_display,tag={tags_model},tag=dl_v130,distance=..24] run summon minecraft:item_display {x} {y + 0.5} {z} {{Tags:[\"dl_story_model\",\"{tags_model}\",\"dl_v130\"],item:{{id:\"minecraft:amethyst_shard\",Count:1b,tag:{{CustomModelData:{model_cmd}}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.0f,1.0f,1.0f]}},view_range:32.0f}}")
    L.append(f"{pre} positioned {x} {y} {z} unless entity @e[type=minecraft:text_display,tag={tags_name},tag=dl_v130,distance=..24] run summon minecraft:text_display {x} {y + 2.2} {z} {{Tags:[\"dl_story_name\",\"{tags_name}\",\"dl_v130\"],billboard:\"center\",alignment:\"center\",background:0,shadow:1b,see_through:0b,view_range:32.0f,text:'{name_json}'}}")
    return "\n".join(L)


def npc_text(name, sub):
    # 文件内保留 \\n，经 SNBT 解析为 \n 再交给 JSON 解析成换行（与现有 ensure_story_* 一致）
    return '{"text":"' + name + '","color":"gold","bold":true,"extra":[{"text":"\\\\n' + sub + '","color":"gray","bold":false}]}'


# ============================ 3. Boss 与奖励 ============================
def boss_spawn_trial():
    return "\n".join([
        "# 唐门试炼守关者：机关傀·墨问（V1.3.0：19500 HP / 攻击 22.1 / 护甲 15.6 / 韧性 10.4 / 抗击退 0.8；技能伤害 ×1.3）",
        'summon minecraft:vindicator ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:19500.0d},{Name:"minecraft:generic.attack_damage",Base:22.1d},{Name:"minecraft:generic.movement_speed",Base:0.29d},{Name:"minecraft:generic.armor",Base:15.6d},{Name:"minecraft:generic.armor_toughness",Base:10.4d},{Name:"minecraft:generic.knockback_resistance",Base:0.8d},{Name:"minecraft:generic.follow_range",Base:64.0d}],Health:19500.0f,CustomName:\'{"text":"唐门试炼守关者·机关傀「墨问」","italic":false,"color":"gold","bold":true}\',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_tangmen_trial","dl_tm_boss","dl_v130"],DeathLootTable:"douluo:entities/boss_tangmen_trial",DeathLootTableSeed:0L,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{id:"minecraft:iron_boots",Count:1b},{id:"minecraft:iron_leggings",Count:1b},{id:"minecraft:iron_chestplate",Count:1b},{id:"minecraft:iron_helmet",Count:1b}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}',
        'summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_tangmen_trial","dl_v130"]}',
        'summon minecraft:item_display ~ ~0.52 ~ {Tags:["dl_boss_model","dl_boss_model_tangmen_trial","dl_v130"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7050}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.05f,1.05f,1.05f]},view_range:64.0f}',
    ])


def boss_spawn_garden():
    return "\n".join([
        "# 药园守护兽：冰火毒蛟（V1.3.0：24650 HP / 攻击 26.1 / 护甲 14.5 / 韧性 8.7 / 抗击退 0.75；技能伤害 ×1.45）",
        'summon minecraft:ravager ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:24650.0d},{Name:"minecraft:generic.attack_damage",Base:26.1d},{Name:"minecraft:generic.movement_speed",Base:0.31d},{Name:"minecraft:generic.armor",Base:14.5d},{Name:"minecraft:generic.armor_toughness",Base:8.7d},{Name:"minecraft:generic.knockback_resistance",Base:0.75d},{Name:"minecraft:generic.follow_range",Base:64.0d}],Health:24650.0f,CustomName:\'{"text":"冰火毒蛟·药园守护兽","italic":false,"color":"aqua","bold":true}\',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_garden_guardian","dl_tm_boss","dl_v130"],DeathLootTable:"douluo:entities/boss_garden_guardian",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}',
        'summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_garden_guardian","dl_v130"]}',
        'summon minecraft:item_display ~ ~0.52 ~ {Tags:["dl_boss_model","dl_boss_model_garden_guardian","dl_v130"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7051}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.35f,1.35f,1.35f]},view_range:64.0f}',
    ])


def build_story_functions():
    files = {}
    # load
    scores = []
    for i in range(6):
        scores += [f"dl_sb_q{i}", f"dl_sb_a{i}"]
    scores += ["dl_sb_migrated", "dl_bone", "dl_forge_lv", "dl_forge_exp", "dl_alch_lv", "dl_alch_exp",
               "dl_herb_mask", "dl_tm_passive", "dl_tm_story", "dl_tm_fight", "dl_tm_harvest", "dl_tm_built", "dl_tm_cd"]
    files["load.mcfunction"] = "\n".join([
        "# v1.3.0 唐门秘境加载初始化",
        "scoreboard players add @a dl_sb_q0 0",
        *[f"scoreboard players add @a {s} 0" for s in scores if s not in ("dl_sb_q0", "dl_bone")],
        "execute in douluo:tangmen_realm run forceload add -5 -5 5 5",
        "function douluo:gameplay/tangmen/ensure_tangmen_keeper",
        "function douluo:gameplay/tangmen/ensure_dugu_garden",
    ])
    files["ensure_realm.mcfunction"] = "\n".join([
        "# 三地标完整且地形版本为 2（V1.3.0 60 格高墙版）→ 跳过；否则在未处于分帧构建(#tm_build=1..)时分帧重建",
        "# FTB 任务「唐门秘境」进度：进入唐门秘境即授予（已授予则不再执行）",
        "execute unless entity @s[advancements={douluo:gameplay/tangmen/enter=true}] run advancement grant @s only douluo:gameplay/tangmen/enter",
        "scoreboard players set #tm_ok dl_tmp 0",
        "scoreboard players set #tm_chk dl_tmp 0",
        "execute if block 0 -17 0 minecraft:polished_andesite run scoreboard players add #tm_chk dl_tmp 1",
        "execute if block -56 -17 -56 minecraft:polished_blackstone_bricks run scoreboard players add #tm_chk dl_tmp 1",
        "execute if block 56 -17 56 minecraft:sea_lantern run scoreboard players add #tm_chk dl_tmp 1",
        "execute if score #tm_chk dl_tmp matches 3 if score #tm_ver dl_tmp matches 2 run scoreboard players set #tm_ok dl_tmp 1",
        "execute unless score #tm_ok dl_tmp matches 1 unless score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_all",
    ])
    # V1.3.0 性能优化：build_all 拆成 per-tick 分帧构建（每 tick 执行 build_cNNN 一段）
    blines = build_all()
    CHUNK = 120
    chunks = [blines[i:i + CHUNK] for i in range(0, len(blines), CHUNK)]
    n_chunks = len(chunks)
    files["build_all.mcfunction"] = "\n".join([
        "# V1.3.0 唐门秘境构建启动（分帧）：这里只登记进度，实际由 build_step 每 tick 执行一段 build_cNNN，避免一次执行上万条命令造成卡顿",
        "scoreboard players set #tm_built dl_tm_built 0",
        "scoreboard players set #tm_build dl_tmp 1",
    ])
    for ci, ch in enumerate(chunks, 1):
        files["build_c%03d.mcfunction" % ci] = "# 唐门秘境分帧构建 %d/%d（每段约 %d 条命令）\n" % (ci, n_chunks, CHUNK) + "\n".join(ch)
    step = ["# V1.3.0 唐门秘境分帧构建驱动：每 tick 执行一段；全部完成后置 dl_tm_built=1 与地形版本 #tm_ver dl_tmp=2"]
    for ci in range(1, n_chunks + 1):
        step.append("execute if score #tm_build dl_tmp matches %d run function douluo:gameplay/tangmen/build_c%03d" % (ci, ci))
    step += [
        "execute if score #tm_build dl_tmp matches 1.. run scoreboard players add #tm_build dl_tmp 1",
        "execute if score #tm_build dl_tmp matches %d.. run scoreboard players set #tm_fin dl_tmp 1" % (n_chunks + 1),
        "execute if score #tm_fin dl_tmp matches 1 run scoreboard players set #tm_build dl_tmp 0",
        "execute if score #tm_fin dl_tmp matches 1 run scoreboard players set #tm_built dl_tm_built 1",
        "execute if score #tm_fin dl_tmp matches 1 run scoreboard players set #tm_ver dl_tmp 2",
        "execute if score #tm_fin dl_tmp matches 1 run scoreboard players set #tm_fin dl_tmp 0",
    ]
    files["build_step.mcfunction"] = "\n".join(step)
    files["ensure_lou_gao.mcfunction"] = ensure_npc("lou_gao", "minecraft:overworld", 1345, 72, -1673, 7043,
                                                    npc_text("楼高", "铁匠协会会长 · 天斗城工坊街"), "楼高")
    files["ensure_tangmen_keeper.mcfunction"] = ensure_npc("tangmen_keeper", "douluo:tangmen_realm", 0, -16, 18, 7044,
                                                           npc_text("唐门守碑人·墨问", "唐门遗址 · 试炼守关者"), "守碑人")
    files["ensure_dugu_garden.mcfunction"] = ensure_npc("dugu_garden", "douluo:tangmen_realm", 67, -16, 56, 7045,
                                                        npc_text("独孤博", "毒斗罗 · 冰火两仪眼药园"), "独孤博")

    # second_tick
    files["second_tick.mcfunction"] = "\n".join([
        "# v1.3.0 唐门秘境每秒逻辑：药园采集冷却 / 玩家进入时构建秘境 / NPC 兜底 / 战斗清理 / Boss 技能 / 讨伐结算",
        "execute as @a[scores={dl_tm_harvest=1..}] run scoreboard players remove @s dl_tm_harvest 1",
        "execute as @a at @s if dimension douluo:tangmen_realm run function douluo:gameplay/tangmen/ensure_realm",
        "execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @e[type=minecraft:marker,tag=dl_story_tangmen_keeper,tag=dl_v130,distance=..8] run function douluo:gameplay/tangmen/ensure_tangmen_keeper",
        "execute in douluo:tangmen_realm positioned 67 -16 56 unless entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,tag=dl_v130,distance=..8] run function douluo:gameplay/tangmen/ensure_dugu_garden",
        "execute as @a[scores={dl_tm_fight=1..}] at @s unless dimension douluo:tangmen_realm run scoreboard players set @s dl_tm_fight 0",
        "execute as @a[tag=dl_nofly] unless score @s dl_tm_fight matches 1..2 run tag @s remove dl_nofly",
        "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]",
        "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill @e[tag=dl_boss_model_tangmen_trial]",
        "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}] run kill @e[tag=dl_boss_anchor_tangmen_trial]",
        "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}] run kill @e[type=!minecraft:player,tag=dl_boss_garden_guardian]",
        "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}] run kill @e[tag=dl_boss_model_garden_guardian]",
        "execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}] run kill @e[tag=dl_boss_anchor_garden_guardian]",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial] run scoreboard players add @s dl_tm_cd 1",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=3..3}] at @s run function douluo:gameplay/tangmen/trial_volley",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=5..5}] at @s run function douluo:gameplay/tangmen/trial_blast",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_tangmen_trial,scores={dl_tm_cd=5..5}] run scoreboard players set @s dl_tm_cd 0",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian] run scoreboard players add @s dl_tm_cd 1",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=2..2}] at @s run function douluo:gameplay/tangmen/garden_mist",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=4..4}] at @s run function douluo:gameplay/tangmen/garden_burst",
        "execute in douluo:tangmen_realm as @e[tag=dl_boss_garden_guardian,scores={dl_tm_cd=4..4}] run scoreboard players set @s dl_tm_cd 0",
        "execute as @a[scores={dl_tm_fight=1}] at @s if dimension douluo:tangmen_realm unless entity @e[type=!minecraft:player,tag=dl_boss_tangmen_trial,distance=..128] run function douluo:gameplay/tangmen/reward_trial",
        "execute as @a[scores={dl_tm_fight=2}] at @s if dimension douluo:tangmen_realm unless entity @e[type=!minecraft:player,tag=dl_boss_garden_guardian,distance=..128] run function douluo:gameplay/tangmen/reward_garden",
    ])

    # Boss 技能
    files["trial_volley.mcfunction"] = "\n".join([
        "particle minecraft:crit ~ ~2.2 ~ 2.5 0.8 2.5 0.15 70",
        "particle minecraft:enchanted_hit ~ ~2.2 ~ 2.0 0.6 2.0 0.1 40",
        "playsound minecraft:entity.arrow.shoot hostile @a ~ ~ ~ 1.0 0.75",
        "execute as @a[distance=..22] at @s run damage @s 8 minecraft:mob_attack",
        "execute as @a[distance=..22] at @s run effect give @s minecraft:slowness 2 0 true",
    ])
    files["trial_blast.mcfunction"] = "\n".join([
        "particle minecraft:explosion_emitter ~ ~0.5 ~ 0.4 0.2 0.4 0 1",
        "particle minecraft:crit ~ ~1 ~ 3 0.4 3 0.2 80",
        "playsound minecraft:entity.generic.explode hostile @a ~ ~ ~ 1.0 0.8",
        "execute as @a[distance=..7] at @s run damage @s 16 minecraft:mob_attack",
        "execute as @a[distance=..9] at @s run effect give @s minecraft:slowness 4 1 true",
        "execute as @a[distance=..9] at @s run effect give @s minecraft:weakness 4 0 true",
    ])
    files["garden_mist.mcfunction"] = "\n".join([
        "particle minecraft:item_slime ~ ~1 ~ 5 0.8 5 0.08 80",
        "particle minecraft:flame ~ ~1 ~ 4 0.5 4 0.02 30",
        "playsound minecraft:entity.ravager.roar hostile @a ~ ~ ~ 0.9 1.0",
        "execute as @a[distance=..12] at @s run effect give @s minecraft:poison 4 1 true",
        "execute as @a[distance=..16] at @s run effect give @s minecraft:slowness 3 0 true",
    ])
    files["garden_burst.mcfunction"] = "\n".join([
        "particle minecraft:explosion ~ ~0.8 ~ 1 0.2 1 0 2",
        "particle minecraft:flame ~ ~0.8 ~ 4 0.4 4 0.15 80",
        "particle minecraft:item_snowball ~ ~0.8 ~ 4 0.4 4 0.15 80",
        "playsound minecraft:entity.generic.explode hostile @a ~ ~ ~ 0.9 1.2",
        "execute as @a[distance=..10] at @s run damage @s 14.5 minecraft:mob_attack",
        "execute as @a[distance=..10] at @s run effect give @s minecraft:wither 3 0 true",
    ])
    files["spawn_trial_boss.mcfunction"] = boss_spawn_trial()
    files["spawn_garden_boss.mcfunction"] = boss_spawn_garden()

    # 对话：楼高
    lou = [
        chat("===== 铁匠协会会长 · 楼高 =====", "gold", True),
        chat("楼高放下铁锤，炉火映得他满脸通红：“唐门的东西？嘿，三百年前那场大火之后，就只剩传说喽。”", "white"),
        "execute if score @s dl_tm_story matches 0 run " + chat("“不过老夫前些日子淘到一枚唐门秘境令，里头封着一处秘境坐标。你若肯替我去探探路，这令牌与一份工坊补给就归你。”", "white"),
        "execute if score @s dl_tm_story matches 0 run " + tellraw([click_btn("[接下委托：探访唐门遗址]", 136, "获得唐门·秘境令与工坊补给，开启唐门工坊支线", "gold")]),
        "execute if score @s dl_tm_story matches 1.. run " + chat("“秘境令可以反复使用：拿在手里右键就能进入唐门遗址。正门里有个守碑人，报我的名字。”", "gray"),
        "execute if score @s dl_tm_story matches 1.. run " + chat("工坊提示：按 C 打开魂师面板，点击左侧「工坊」可锻造魂骨匣、唐门暗器与秘籍，也可炼药；点击「魂骨」查看六部位魂骨属性。", "aqua"),
        "execute if score @s dl_tm_story matches 1.. run " + chat("锻造与炼药可以双修，等级上限 Lv.10；鬼影迷踪闪避按 V（Combat Roll）。", "gray"),
        tellraw([click_btn("[查看工坊与魂骨操作提示]", 15, "打开主线/支线进度面板", "aqua")]),
    ]
    files["talk_lou_gao.mcfunction"] = "\n".join(lou)

    keeper = [
        chat("===== 唐门守碑人 · 墨问 =====", "gold", True),
        chat("石门后的身影缓缓转身，机关眼泛着冷光：“唐门虽已成废墟，试炼的规矩还在。”", "white"),
        "execute if score @s dl_tm_story matches 0 run " + chat("“你没有楼高的引荐？先回天斗城工坊街找楼高，接下他的委托再来。”", "gray"),
        "execute if score @s dl_tm_story matches 1 run " + chat("“既有楼主信物，便按唐门旧例：入试炼场，击败守关机关傀『墨问』，胜者可得唐门绝学与魂骨匣。”", "white"),
        "execute if score @s dl_tm_story matches 1 run " + tellraw([click_btn("[接受唐门试炼：挑战守关机关傀]", 138, "传送至唐门试炼场，挑战 19500 血守关 Boss", "gold")]),
        "execute if score @s dl_tm_story matches 2 run " + chat("“试炼尚未结束。机关傀还在试炼场等你，击败它再来复命。”", "yellow"),
        "execute if score @s dl_tm_story matches 2 run " + tellraw([click_btn("[重新进入试炼场]", 138, "重置并重新挑战唐门试炼守关者", "gold")]),
        "execute if score @s dl_tm_story matches 3 run " + chat("“试炼已过。去冰火两仪眼药园找独孤博——那里的仙草与药草，才是唐门炼药的根基。”", "white"),
        "execute if score @s dl_tm_story matches 3 run " + tellraw([click_btn("[前往冰火两仪眼药园]", 139, "传送至药园西门", "aqua")]),
        "execute if score @s dl_tm_story matches 4 run " + chat("“药园守护兽尚在，先去帮独孤博解决它。”", "yellow"),
        "execute if score @s dl_tm_story matches 5.. run " + chat("“你已得唐门认可。药园药草每 10 分钟可采一轮；魂骨匣、暗器与秘籍皆可在魂师面板→工坊锻造。”", "gray"),
        "execute if score @s dl_tm_story matches 5.. run " + tellraw([click_btn("[前往冰火两仪眼药园]", 139, "传送至药园西门", "aqua")]),
        tellraw([click_btn("[离开唐门秘境（返回天斗城）]", 143, "传送回天斗城工坊街楼高身旁", "gray")]),
    ]
    files["talk_keeper.mcfunction"] = "\n".join(keeper)

    dugu = [
        chat("===== 毒斗罗 · 独孤博（药园） =====", "gold", True),
        chat("独孤博负手立于泉边，碧绿毒雾在袖口若隐若现：“药园不欢迎莽夫。唐门守碑人认可你了？”", "white"),
        "execute if score @s dl_tm_story matches ..2 run " + chat("“先通过唐门试炼，让守碑人放行再说。”", "gray"),
        "execute if score @s dl_tm_story matches 3 run " + chat("“这泉眼一半极寒、一半极炎，寻常人沾着就死。可它养出的药草，是炼制魂药与淬体仙草的宝贝。”", "white"),
        "execute if score @s dl_tm_story matches 3 run " + chat("“只是最近泉眼北侧盘着一条冰火毒蛟，把药圃糟蹋得不成样子。你若能除掉它，药园便向你开放。”", "yellow"),
        "execute if score @s dl_tm_story matches 3 run " + tellraw([click_btn("[挑战药园守护兽·冰火毒蛟]", 141, "传送至药园战斗位，挑战 24650 血守护兽", "gold")]),
        "execute if score @s dl_tm_story matches 4 run " + chat("“毒蛟还盘踞在泉眼北侧。小心它的毒雾与冰火爆发，别硬吃。”", "yellow"),
        "execute if score @s dl_tm_story matches 4 run " + tellraw([click_btn("[重新挑战守护兽（重置战斗）]", 141, "重置并重新挑战冰火毒蛟", "gold")]),
        "execute if score @s dl_tm_story matches 5.. run " + chat("“仙草每人首次炼化才有永久药力，重复服用不会叠加；药圃药草每 10 分钟可采一轮。”", "white"),
        "execute if score @s dl_tm_story matches 5.. if score @s dl_tm_harvest matches ..0 run " + tellraw([click_btn("[采集一轮药草]", 142, "获得 5 普通药草 + 1 冰火灵液 + 15 金魂币（冷却 10 分钟）", "aqua")]),
        "execute if score @s dl_tm_story matches 5.. if score @s dl_tm_harvest matches 1.. run " + tellraw({"text": "药草正在生长，还需 ", "color": "gray", "extra": [{"score": {"name": "@s", "objective": "dl_tm_harvest"}, "color": "yellow"}, {"text": " 秒可再次采集。", "color": "gray"}]}),
        "execute if score @s dl_tm_story matches 5.. run " + tellraw([click_btn("[再次挑战守护兽（可重复获取奖励）]", 141, "重置并再次挑战冰火毒蛟", "gold")]),
        "execute if score @s dl_tm_story matches 5.. run " + chat("按 C 打开魂师面板→工坊，可用药草与冰火灵液炼药；右键仙草可首次炼化获得永久小幅加成。", "aqua"),
        tellraw([click_btn("[离开唐门秘境（返回天斗城）]", 143, "传送回天斗城工坊街楼高身旁", "gray")]),
    ]
    files["talk_dugu.mcfunction"] = "\n".join(dugu)

    # 行动函数
    files["accept_quest.mcfunction"] = "\n".join([
        "scoreboard players set @s dl_tm_story 1",
        "advancement grant @s only douluo:gameplay/tangmen/quest",
        give(2320, 1),
        give(2330, 4),
        give(2335, 1),
        give(2201, 30),
        "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.7 1.2",
        chat("【唐门工坊】已接下楼高的委托：获得「唐门·秘境令」、普通药草 ×4、冰火灵液 ×1、金魂币 ×30。", "gold", True),
        chat("提示：手持秘境令右键进入唐门秘境；按 C → 工坊/魂骨 可使用新系统。", "yellow"),
    ])
    files["start_trial.mcfunction"] = "\n".join([
        "execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_tangmen_trial]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_tangmen_trial]",
        "scoreboard players set @s dl_tm_fight 1",
        "tag @s add dl_nofly",
        "execute if score @s dl_tm_story matches 1..2 run scoreboard players set @s dl_tm_story 2",
        "execute in douluo:tangmen_realm run tp @s -45.5 -16.0 -56.5 90 0",
        "execute in douluo:tangmen_realm positioned -56 -16 -56 run function douluo:gameplay/tangmen/spawn_trial_boss",
        "effect give @s minecraft:resistance 3 4 true",
        "title @s title {\"text\":\"唐 门 试 炼\",\"color\":\"gold\",\"bold\":true}",
        "title @s subtitle {\"text\":\"击败守关者·机关傀「墨问」\",\"color\":\"yellow\"}",
        "title @s times 6 40 12",
        "playsound minecraft:block.anvil.land master @s ~ ~ ~ 1.0 0.8",
        chat("守碑人抬手结印，试炼场入口轰然开启——", "gold"),
    ])
    files["start_garden.mcfunction"] = "\n".join([
        "execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_garden_guardian]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_garden_guardian]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_garden_guardian]",
        "scoreboard players set @s dl_tm_fight 2",
        "tag @s add dl_nofly",
        "execute if score @s dl_tm_story matches 3..4 run scoreboard players set @s dl_tm_story 4",
        "execute in douluo:tangmen_realm run tp @s 40.5 -16.0 56.5 -90 0",
        "execute in douluo:tangmen_realm positioned 56 -16 44 run function douluo:gameplay/tangmen/spawn_garden_boss",
        "effect give @s minecraft:resistance 3 4 true",
        "title @s title {\"text\":\"冰 火 毒 蛟\",\"color\":\"aqua\",\"bold\":true}",
        "title @s subtitle {\"text\":\"击败药园守护兽\",\"color\":\"yellow\"}",
        "title @s times 6 40 12",
        "playsound minecraft:entity.ravager.roar master @s ~ ~ ~ 1.0 0.9",
        chat("独孤博拂袖退开：“去吧，让它看看唐门的本事。”", "gold"),
    ])
    files["harvest_ok.mcfunction"] = "\n".join([
        "scoreboard players set @s dl_tm_harvest 600",
        "advancement grant @s only douluo:gameplay/tangmen/harvest",
        give(2330, 5),
        give(2335, 1),
        give(2201, 15),
        "playsound minecraft:block.grass.break master @s ~ ~ ~ 0.9 1.1",
        "particle minecraft:happy_villager ~ ~1 ~ 0.8 0.6 0.8 0.1 20",
        tellraw([{"text": "【药园采集】获得 ", "color": "light_purple", "italic": False}, {"text": "普通药草 ×5、冰火灵液 ×1、金魂币 ×15", "color": "aqua"}, {"text": "。10 分钟后可再次采集。", "color": "gray"}]),
    ])
    files["actions.mcfunction"] = "\n".join([
        "# 唐门剧情按钮动作路由（dl_trigger 136/138/139/141/142/143）",
        "execute if score @s dl_trigger matches 136 if score @s dl_tm_story matches 0 run function douluo:gameplay/tangmen/accept_quest",
        "execute if score @s dl_trigger matches 136 if score @s dl_tm_story matches 1.. run " + chat("你已接下楼高的委托：手持「唐门·秘境令」右键进入唐门秘境，在遗址正门内找守碑人墨问。", "gray"),
        "execute if score @s dl_trigger matches 138 unless score @s dl_tm_story matches 1.. run " + chat("需先在天斗城工坊街找楼高接下委托。", "red"),
        "execute if score @s dl_trigger matches 138 if score @s dl_tm_story matches 1.. run function douluo:gameplay/tangmen/start_trial",
        "execute if score @s dl_trigger matches 139 unless score @s dl_tm_story matches 3.. run " + chat("需先通过唐门试炼，守碑人才会放行药园。", "red"),
        "execute if score @s dl_trigger matches 139 if score @s dl_tm_story matches 3.. run function douluo:gameplay/tangmen/go_garden",
        "execute if score @s dl_trigger matches 141 unless score @s dl_tm_story matches 3.. run " + chat("需先通过唐门试炼，独孤博才允许你挑战守护兽。", "red"),
        "execute if score @s dl_trigger matches 141 if score @s dl_tm_story matches 3.. run function douluo:gameplay/tangmen/start_garden",
        "execute if score @s dl_trigger matches 142 unless score @s dl_tm_story matches 5.. run " + chat("需先击败药园守护兽，药园才会向你开放。", "red"),
        "execute if score @s dl_trigger matches 142 if score @s dl_tm_story matches 5.. if score @s dl_tm_harvest matches 1.. run " + tellraw([{"text": "药草正在生长，还需 ", "color": "gray"}, {"score": {"name": "@s", "objective": "dl_tm_harvest"}, "color": "yellow"}, {"text": " 秒才能再次采集。", "color": "gray"}]),
        "execute if score @s dl_trigger matches 142 if score @s dl_tm_story matches 5.. if score @s dl_tm_harvest matches ..0 run function douluo:gameplay/tangmen/harvest_ok",
        "execute if score @s dl_trigger matches 143 run function douluo:gameplay/tangmen/leave_realm",
    ])
    files["go_garden.mcfunction"] = "\n".join([
        "execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0",
        "title @s title {\"text\":\"冰 火 两 仪 眼\",\"color\":\"aqua\",\"bold\":true}",
        "title @s subtitle {\"text\":\"去药园深处找独孤博\",\"color\":\"gray\"}",
        "title @s times 6 35 10",
        chat("你踏入冰火两仪眼药园，寒热两股气息扑面而来。独孤博在泉眼东侧等你。", "aqua"),
    ])
    files["leave_realm.mcfunction"] = "\n".join([
        "tag @s remove dl_nofly",
        "execute in minecraft:overworld run tp @s 1346.5 72.0 -1677.5 0 0",
        chat("机关纹路一闪，你回到了天斗城工坊街。", "gray"),
    ])

    # 奖励：试炼
    trial_first = [
        give(2201, 80), give(2217, 6), give(2218, 4), give(2431, 1), give(2310, 1), give(2331, 1),
        "playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2",
        "particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60",
        chat("◈ 唐门试炼通过！获得 80 金魂币、6 魂环结晶、4 魂骨碎片、千年魂骨匣 ×1、绝学《紫极魔瞳》、仙草·八角玄冰草 ×1。", "gold", True),
        chat("按 C → 魂骨 可查看并吸收魂骨匣开出的魂骨；按 C → 工坊 可锻造与炼药。", "yellow"),
        "title @s title {\"text\":\"试 炼 通 过\",\"color\":\"gold\",\"bold\":true}",
        "title @s subtitle {\"text\":\"唐门工坊与魂骨系统已开放\",\"color\":\"yellow\"}",
        "title @s times 8 40 12",
    ]
    trial_repeat = [
        give(2201, 40), give(2217, 3), give(2218, 2), give(2335, 1),
        "playsound douluo:true_body master @s ~ ~ ~ 0.6 1.25",
        chat("◈ 再次通过唐门试炼：获得 40 金魂币、3 魂环结晶、2 魂骨碎片、冰火灵液 ×1。", "gold", True),
    ]
    files["reward_trial_first.mcfunction"] = "\n".join(trial_first)
    files["reward_trial_repeat.mcfunction"] = "\n".join(trial_repeat)
    files["reward_trial.mcfunction"] = "\n".join([
        "scoreboard players set @s dl_tm_fight 0",
        "tag @s remove dl_nofly",
        "advancement grant @s only douluo:gameplay/tangmen/trial_win",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_tangmen_trial]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_tangmen_trial]",
        "execute if score @s dl_tm_story matches 2 run function douluo:gameplay/tangmen/reward_trial_first",
        "execute unless score @s dl_tm_story matches 2 run function douluo:gameplay/tangmen/reward_trial_repeat",
        "execute if score @s dl_tm_story matches 2 run scoreboard players set @s dl_tm_story 3",
        "execute in douluo:tangmen_realm run tp @s 2.5 -16.0 24.5 180 0",
    ])
    # 奖励：药园
    garden_first = [
        give(2201, 100), give(2217, 8), give(2218, 5), give(2431, 2),
        give(2332, 1), give(2333, 1), give(2334, 1), give(2220, 2), give(2335, 3),
        "playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2",
        "particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60",
        chat("◈ 药园守护兽已伏诛！获得 100 金魂币、8 魂环结晶、5 魂骨碎片、千年魂骨匣 ×2、四色仙草各 ×1、绮罗郁金香 ×2、冰火灵液 ×3。", "gold", True),
        chat("药园已开放：与独孤博对话每 10 分钟可采集一轮药草；仙草首次炼化永久生效。", "aqua"),
        "title @s title {\"text\":\"药 园 开 放\",\"color\":\"aqua\",\"bold\":true}",
        "title @s subtitle {\"text\":\"冰火两仪眼药草可周期采集\" ,\"color\":\"yellow\"}",
        "title @s times 8 40 12",
    ]
    garden_repeat = [
        give(2201, 50), give(2217, 4), give(2218, 2), give(2335, 2), give(2330, 3),
        "playsound douluo:true_body master @s ~ ~ ~ 0.6 1.25",
        chat("◈ 再次击败药园守护兽：获得 50 金魂币、4 魂环结晶、2 魂骨碎片、冰火灵液 ×2、普通药草 ×3。", "gold", True),
    ]
    files["reward_garden_first.mcfunction"] = "\n".join(garden_first)
    files["reward_garden_repeat.mcfunction"] = "\n".join(garden_repeat)
    files["reward_garden.mcfunction"] = "\n".join([
        "scoreboard players set @s dl_tm_fight 0",
        "tag @s remove dl_nofly",
        "advancement grant @s only douluo:gameplay/tangmen/garden_win",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_garden_guardian]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_garden_guardian]",
        "execute if score @s dl_tm_story matches 4 run function douluo:gameplay/tangmen/reward_garden_first",
        "execute unless score @s dl_tm_story matches 4 run function douluo:gameplay/tangmen/reward_garden_repeat",
        "execute if score @s dl_tm_story matches 4 run scoreboard players set @s dl_tm_story 5",
        "execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0",
    ])

    # 作弊函数
    all_bones = []
    attrs = [8, 6, 1, 4, 7, 2]
    for i in range(6):
        all_bones.append(f"scoreboard players set @s dl_sb_q{i} 4")
        all_bones.append(f"scoreboard players set @s dl_sb_a{i} {attrs[i]}")
    files["cheat_bones_max.mcfunction"] = "\n".join([*all_bones, "scoreboard players set @s dl_bone 6", "scoreboard players set @s dl_sb_migrated 1"] + [chat("已发放六部位十万年魂骨（头骨·精神、躯干·生命、左臂·力量、右臂·火、左腿·疾风、右腿·冰），按 C → 魂骨 查看，按 B 释放魂骨技。", "gold")])
    files["cheat_bones_reset.mcfunction"] = "\n".join([f"scoreboard players set @s dl_sb_q{i} 0" for i in range(6)] + [f"scoreboard players set @s dl_sb_a{i} 0" for i in range(6)] + ["scoreboard players set @s dl_bone 0", "scoreboard players set @s dl_sb_migrated 1", chat("已清空全部魂骨。", "gray")])
    files["cheat_workshop_lv10.mcfunction"] = "\n".join([
        "scoreboard players set @s dl_forge_lv 10", "scoreboard players set @s dl_forge_exp 0",
        "scoreboard players set @s dl_alch_lv 10", "scoreboard players set @s dl_alch_exp 0",
        chat("锻造与炼药已提升至 Lv.10（满级），全部配方解锁。", "gold"),
    ])
    files["cheat_unlock.mcfunction"] = "\n".join([
        "scoreboard players set @s dl_tm_story 5", "scoreboard players set @s dl_tm_fight 0", "scoreboard players set @s dl_tm_harvest 0", "tag @s remove dl_nofly",
        "scoreboard players set @s dl_tm_passive 7", "scoreboard players set @s dl_herb_mask 31",
        "advancement grant @s only douluo:gameplay/tangmen/enter",
        "advancement grant @s only douluo:gameplay/tangmen/quest",
        "advancement grant @s only douluo:gameplay/tangmen/trial_win",
        "advancement grant @s only douluo:gameplay/tangmen/garden_win",
        "advancement grant @s only douluo:gameplay/tangmen/harvest",
        give(2320, 1), give(2201, 500), give(2217, 30), give(2218, 30), give(2330, 20), give(2335, 10),
        give(2331, 1), give(2332, 1), give(2333, 1), give(2334, 1), give(2220, 2),
        chat("已解锁唐门工坊全部内容（剧情阶段 5 + 满被动 + 满仙草图鉴 + 材料与金魂币）。", "gold"),
    ])
    files["cheat_trial_win.mcfunction"] = "\n".join([
        "execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_tangmen_trial]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_tangmen_trial]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_tangmen_trial]",
        "scoreboard players set @s dl_tm_story 3", "scoreboard players set @s dl_tm_fight 0", "tag @s remove dl_nofly",
        "advancement grant @s only douluo:gameplay/tangmen/quest",
        "advancement grant @s only douluo:gameplay/tangmen/enter",
        "advancement grant @s only douluo:gameplay/tangmen/trial_win",
        chat("已跳过唐门试炼（剧情阶段设为 3，可找守碑人前往药园）。", "gold"),
    ])
    files["cheat_garden_win.mcfunction"] = "\n".join([
        "execute in douluo:tangmen_realm run kill @e[type=!minecraft:player,tag=dl_boss_garden_guardian]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_model_garden_guardian]",
        "execute in douluo:tangmen_realm run kill @e[tag=dl_boss_anchor_garden_guardian]",
        "scoreboard players set @s dl_tm_story 5", "scoreboard players set @s dl_tm_fight 0", "scoreboard players set @s dl_tm_harvest 0", "tag @s remove dl_nofly",
        "advancement grant @s only douluo:gameplay/tangmen/quest",
        "advancement grant @s only douluo:gameplay/tangmen/enter",
        "advancement grant @s only douluo:gameplay/tangmen/trial_win",
        "advancement grant @s only douluo:gameplay/tangmen/garden_win",
        chat("已跳过药园守护兽（剧情阶段设为 5，药园开放，可向独孤博采集药草）。", "gold"),
    ])

    # ---- V1.3.0 FTB 任务「第七章 · 唐门工坊」奖励函数（由 FTB 任务书 command 奖励调用） ----
    files["ftb_enter.mcfunction"] = "\n".join([
        give(2201, 20),
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3",
        chat("【唐门工坊·任务】初入秘境：金魂币 ×20。", "gold"),
    ])
    files["ftb_quest.mcfunction"] = "\n".join([
        give(2201, 30),
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3",
        chat("【唐门工坊·任务】楼高的委托：金魂币 ×30。", "gold"),
    ])
    files["ftb_trial.mcfunction"] = "\n".join([
        give(2201, 50), give(2217, 2),
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3",
        chat("【唐门工坊·任务】通过唐门试炼：金魂币 ×50、魂环结晶 ×2。", "gold"),
    ])
    files["ftb_garden.mcfunction"] = "\n".join([
        give(2201, 80), give(2335, 1),
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3",
        chat("【唐门工坊·任务】击败冰火毒蛟：金魂币 ×80、冰火灵液 ×1。", "aqua"),
    ])
    files["ftb_harvest.mcfunction"] = "\n".join([
        give(2330, 3),
        "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.6 1.3",
        chat("【唐门工坊·任务】首次药园采集：普通药草 ×3。", "aqua"),
    ])
    return files


def patch_existing():
    # scan.mcfunction：在 prompt_show 调用前插入 v130 扫描块
    scan_path = os.path.join(STORY, "scan.mcfunction")
    s = open(scan_path, encoding="utf-8").read()
    if "# v130_tangmen_begin" not in s:
        block = "\n".join([
            "# v130_tangmen_begin",
            "execute at @s if entity @e[type=minecraft:marker,tag=dl_story_lou_gao,distance=..5] run scoreboard players set @s dl_story_near 135",
            "execute at @s if entity @e[type=minecraft:marker,tag=dl_story_tangmen_keeper,distance=..5] run scoreboard players set @s dl_story_near 137",
            "execute at @s if entity @e[type=minecraft:marker,tag=dl_story_dugu_garden,distance=..5] run scoreboard players set @s dl_story_near 140",
            "# v130_tangmen_end",
            "",
        ])
        marker = "execute unless score @s dl_story_near = @s dl_story_shown run function douluo:gameplay/story/prompt_show"
        assert marker in s, "scan marker missing"
        s = s.replace(marker, block + marker, 1)
        w(scan_path, s)

    # prompt_show.mcfunction：追加 135/137/140 提示
    prompt_path = os.path.join(STORY, "prompt_show.mcfunction")
    s = open(prompt_path, encoding="utf-8").read()
    if "# v130_tangmen_begin" not in s:
        lines = ["# v130_tangmen_begin"]
        entries = [
            (135, "楼高", "铁匠协会会长 · 天斗城工坊街", "点击与铁匠协会会长楼高（天斗城工坊街）对话"),
            (137, "唐门守碑人·墨问", "唐门秘境 · 唐门遗址", "点击与唐门守碑人墨问（唐门遗址）对话"),
            (140, "独孤博", "唐门秘境 · 冰火两仪眼药园", "点击与毒斗罗独孤博（冰火两仪眼药园）对话"),
        ]
        for num, name, sub, hover in entries:
            main_btn = tellraw([{"text": f"[与{name}对话] ", "color": "gold", "bold": True, "italic": False,
                                 "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {num}"},
                                 "hoverEvent": {"action": "show_text", "contents": hover}},
                                {"text": f"「{name}」{sub}", "italic": False, "color": "gray"}])
            # tellraw @s 前缀调整
            main_btn = main_btn.replace("tellraw @s ", "tellraw @s ", 1)
            lines.append(f"execute if score @s dl_story_near matches {num} run {main_btn}")
            lines.append(f"execute if score @s dl_story_near matches {num} run title @s actionbar " + jd([{"text": f"§e[对话界面] 与{name.split('·')[0]}对话", "color": "yellow", "bold": False, "italic": False}]))
            lines.append(f"execute if score @s dl_story_near matches {num} run scoreboard players set @s dl_story_shown {num}")
        lines.append("# v130_tangmen_end")
        s = s.rstrip("\n") + "\n" + "\n".join(lines) + "\n"
        w(prompt_path, s)

    # talk_dispatch.mcfunction：追加 135..143 分发
    talk_path = os.path.join(STORY, "talk_dispatch.mcfunction")
    s = open(talk_path, encoding="utf-8").read()
    if "# v130_tangmen_begin" not in s:
        block = "\n".join([
            "# v130_tangmen_begin",
            "execute if score @s dl_trigger matches 135 run function douluo:gameplay/tangmen/talk_lou_gao",
            "execute if score @s dl_trigger matches 137 run function douluo:gameplay/tangmen/talk_keeper",
            "execute if score @s dl_trigger matches 140 run function douluo:gameplay/tangmen/talk_dugu",
            "execute if score @s dl_trigger matches 136 run function douluo:gameplay/tangmen/actions",
            "execute if score @s dl_trigger matches 138..139 run function douluo:gameplay/tangmen/actions",
            "execute if score @s dl_trigger matches 141..143 run function douluo:gameplay/tangmen/actions",
            "# v130_tangmen_end",
        ])
        s = s.rstrip("\n") + "\n" + block + "\n"
        w(talk_path, s)

    # player/trigger.mcfunction：在重置前加入 135..143 分发
    trig_path = os.path.join(ROOT, "player", "trigger.mcfunction")
    s = open(trig_path, encoding="utf-8").read()
    if "# v130_tangmen_begin" not in s:
        block = "\n".join([
            "# v130_tangmen_begin",
            "execute if score @s dl_trigger matches 135..143 run function douluo:gameplay/story/talk_dispatch",
            "# v130_tangmen_end",
            "",
        ])
        marker = "scoreboard players set @s dl_trigger 0"
        idx = s.rfind(marker)
        assert idx >= 0, "trigger reset missing"
        s = s[:idx] + block + s[idx:]
        w(trig_path, s)

    # global/second_tick.mcfunction：追加唐门 tick
    sec_path = os.path.join(ROOT, "global", "second_tick.mcfunction")
    s = open(sec_path, encoding="utf-8").read()
    if "# v130_tangmen_tick_begin" not in s:
        block = "\n".join([
            "# v130_tangmen_tick_begin",
            "function douluo:gameplay/tangmen/second_tick",
            "execute as @a at @s if dimension minecraft:overworld positioned 1345 72 -1673 if entity @s[distance=..48] run function douluo:gameplay/tangmen/ensure_lou_gao",
            "# v130_tangmen_tick_end",
            "",
        ])
        s = s.rstrip("\n") + "\n" + block
        w(sec_path, s)

    # gameplay/load.mcfunction：追加 v130 块
    load_path = os.path.join(ROOT, "load.mcfunction")
    s = open(load_path, encoding="utf-8").read()
    if "# v130_tangmen_begin" not in s:
        block = "\n".join([
            "# v130_tangmen_begin",
            "scoreboard objectives add dl_sb_migrated dummy",
            "scoreboard objectives add dl_forge_lv dummy",
            "scoreboard objectives add dl_forge_exp dummy",
            "scoreboard objectives add dl_alch_lv dummy",
            "scoreboard objectives add dl_alch_exp dummy",
            "scoreboard objectives add dl_herb_mask dummy",
            "scoreboard objectives add dl_tm_passive dummy",
            "scoreboard objectives add dl_tm_story dummy",
            "scoreboard objectives add dl_tm_fight dummy",
            "scoreboard objectives add dl_tm_harvest dummy",
            "scoreboard objectives add dl_tm_built dummy",
            "scoreboard objectives add dl_tm_cd dummy",
            *[f"scoreboard objectives add dl_sb_q{i} dummy" for i in range(6)],
            *[f"scoreboard objectives add dl_sb_a{i} dummy" for i in range(6)],
            "function douluo:gameplay/tangmen/load",
            "# v130_tangmen_end",
            "",
        ])
        s = s.rstrip("\n") + "\n" + block
        w(load_path, s)

    # gameplay/tick.mcfunction：追加 V1.3.0 唐门分帧构建驱动（每 tick 推进一段 build_cNNN）
    tick_path = os.path.join(ROOT, "tick.mcfunction")
    s = open(tick_path, encoding="utf-8").read()
    if "# v130_tangmen_build_begin" not in s:
        block = "\n".join([
            "# v130_tangmen_build_begin",
            "execute if score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_step",
            "# v130_tangmen_build_end",
            "",
        ])
        s = s.rstrip("\n") + "\n" + block
        w(tick_path, s)


def main():
    files = build_story_functions()
    for name, content in files.items():
        w(os.path.join(TM, name), content)
    patch_existing()
    # 空战利品表（奖励由 reward_* 函数发放）
    lt_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(ROOT))), "loot_tables", "entities")
    # ROOT=.../functions/gameplay -> data/douluo/functions/gameplay; 上三级为 data/douluo? handle explicitly
    data_douluo = os.path.abspath(os.path.join(ROOT, "..", ".."))
    lt_dir = os.path.join(data_douluo, "loot_tables", "entities")
    os.makedirs(lt_dir, exist_ok=True)
    for key in ("boss_tangmen_trial", "boss_garden_guardian"):
        w(os.path.join(lt_dir, f"{key}.json"), '{"type":"minecraft:entity","pools":[]}')
    print("generated", len(files), "tangmen functions; build_all lines:", files["build_all.mcfunction"].count("\n") + 1)


if __name__ == "__main__":
    main()