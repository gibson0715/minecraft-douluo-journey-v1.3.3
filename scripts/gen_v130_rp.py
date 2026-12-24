# -*- coding: utf-8 -*-
"""V1.3.0 资源包增量：新物品图标/模型 + 楼高/守碑人/独孤博/机关傀 NPC 3D 模型 + 覆盖注册。"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rp_entities
from rp_core import PACK_ROOT
from gen_v35_story_models import pal

ICON_DIR = PACK_ROOT / "assets" / "douluo" / "textures" / "item"
MODEL_DIR = PACK_ROOT / "assets" / "douluo" / "models" / "item"
ICON_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

QUALITY_BONE_COLORS = {
    1: ("#d8d0b8", "#8a8068", "#6ac888"),
    2: ("#c8e0ff", "#5a86c8", "#58b8ff"),
    3: ("#e8d0ff", "#8a5ac8", "#c070ff"),
    4: ("#fff0c0", "#d89a3a", "#ff8a3a"),
}
PART_GEMS = ["#b070ff", "#58d878", "#ff6a5a", "#ff9a3a", "#6ad8ff", "#ffd86a"]


def save_icon(name, draw_fn):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d)
    img.save(ICON_DIR / f"{name}.png")
    (MODEL_DIR / f"{name}.json").write_text(json.dumps({
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"douluo:item/{name}"}
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def draw_box(d, main, dark, light, gem=None):
    d.rectangle([2, 5, 13, 13], fill=main, outline=dark)
    d.rectangle([3, 4, 12, 7], fill=light, outline=dark)
    d.line([2, 8, 13, 8], fill=dark)
    d.rectangle([7, 7, 8, 10], fill="#f0d060" if not gem else gem)
    d.line([2, 6, 13, 6], fill=light)
    d.point([4, 11], fill=dark)
    d.point([11, 11], fill=dark)


def draw_herb(d, petal, stem="#3a8a4a", glow=None):
    d.line([7, 14, 7, 7], fill=stem)
    d.line([8, 14, 8, 7], fill="#2a6a38")
    d.line([5, 10, 7, 12], fill=stem)
    d.line([10, 9, 8, 12], fill=stem)
    petals = [(7, 5), (5, 6), (9, 6), (6, 4), (8, 4), (7, 3), (4, 8), (10, 8)]
    for x, y in petals:
        d.point((x, y), fill=petal)
    d.rectangle([6, 5, 8, 7], fill=glow or petal, outline="#ffffff")
    d.point((7, 6), fill="#fff8c0")


def main():
    icons = {}

    def icon(name):
        def deco(fn):
            icons[name] = fn
            return fn
        return deco

    @icon("tm_xiujian")
    def _(d):
        d.rectangle([2, 6, 13, 12], fill="#7a4a2a", outline="#2a1810")
        d.rectangle([3, 7, 12, 9], fill="#b8783a")
        for x in (4, 6, 8, 10, 12):
            d.line([x, 5, x - 2, 2], fill="#d8e0ec")
        d.rectangle([2, 11, 13, 11], fill="#3a2214")
        d.point([7, 8], fill="#e8c860")

    @icon("tm_lihua")
    def _(d):
        for x, y in [(7, 2), (5, 4), (9, 4), (3, 7), (11, 7), (4, 10), (10, 10), (6, 12), (8, 12), (7, 6)]:
            d.line([7, 13, x, y], fill="#7ae8ff")
        for x, y in [(7, 1), (2, 6), (12, 6), (3, 11), (11, 11), (7, 9), (5, 3), (9, 3)]:
            d.point((x, y), fill="#e8fbff")
        d.rectangle([6, 12, 8, 14], fill="#2a8a9a")

    @icon("tm_tanglian")
    def _(d):
        for i, col in enumerate(["#ff6a4a", "#ffb04a", "#ff4a5a", "#ffd86a"]):
            for dx in range(-3 + i, 4 - i, 2):
                d.point((7 + dx, 7 - 3 + i), fill=col)
                d.point((7 + dx, 7 + 3 - i), fill=col)
                d.point((7 - 3 + i, 7 + dx), fill=col)
                d.point((7 + 3 - i, 7 + dx), fill=col)
        d.rectangle([6, 6, 8, 8], fill="#fff2a0", outline="#d83a2a")
        d.line([7, 9, 7, 14], fill="#3a8a4a")
        d.point((5, 12), fill="#3a8a4a")
        d.point((9, 11), fill="#3a8a4a")

    @icon("tm_ziji")
    def _(d):
        d.ellipse([2, 4, 13, 11], fill="#f0e8f8", outline="#3a1a5a")
        d.ellipse([5, 5, 10, 10], fill="#7a3ac8")
        d.ellipse([6, 6, 9, 9], fill="#d8a8ff")
        d.rectangle([6, 6, 8, 8], fill="#2a0a4a")
        d.point((7, 4), fill="#ffffff")
        d.point((3, 8), fill="#c58cff")

    @icon("tm_xuanyu")
    def _(d):
        d.rounded_rectangle([4, 3, 11, 13], radius=2, fill="#d8f0e8", outline="#2a6a5a")
        d.line([6, 4, 5, 11], fill="#78b8a8")
        for y in (5, 7, 9):
            d.line([7, y, 10, y], fill="#e8c860")
        d.point((8, 12), fill="#6ad8a8")
        d.point((6, 2), fill="#f8fffc")

    @icon("tm_konghe")
    def _(d):
        d.arc([2, 3, 13, 13], 200, 340, fill="#e8e8f0")
        d.line([3, 10, 12, 6], fill="#d8a84a")
        d.line([4, 12, 11, 8], fill="#b8782a")
        d.polygon([(11, 4), (14, 5), (12, 8)], fill="#f0d060")
        d.point((5, 5), fill="#ffffff")
        d.point((8, 10), fill="#ffffff")

    @icon("tm_token")
    def _(d):
        d.polygon([(7, 1), (12, 4), (12, 10), (7, 14), (3, 10), (3, 4)], fill="#f0c84a", outline="#7a5210")
        d.ellipse([5, 5, 10, 10], outline="#8a5a18")
        d.line([7, 4, 7, 11], fill="#fff4b8")
        d.point((7, 7), fill="#5a3a10")
        d.point((8, 8), fill="#5a3a10")

    @icon("herb_common")
    def _(d):
        draw_herb(d, "#6ad86a", glow="#a8f08a")

    @icon("herb_bing")
    def _(d):
        draw_herb(d, "#8ae0ff", stem="#4a8aa8", glow="#f0fbff")
        for x, y in [(3, 4), (12, 5), (4, 11)]:
            d.point((x, y), fill="#d8f6ff")

    @icon("herb_huo")
    def _(d):
        draw_herb(d, "#ff6a3a", stem="#8a3a1a", glow="#ffd06a")
        d.point((5, 3), fill="#ffd86a")
        d.point((10, 4), fill="#ffd86a")

    @icon("herb_shuixian")
    def _(d):
        draw_herb(d, "#f8f8ff", stem="#5a9a6a", glow="#ffe98a")
        d.point((6, 4), fill="#d8e8ff")
        d.point((9, 5), fill="#d8e8ff")

    @icon("herb_wangchuan")
    def _(d):
        d.polygon([(7, 2), (11, 8), (7, 13), (4, 8)], fill="#4ab8e8", outline="#1a4a6a")
        d.line([7, 4, 7, 10], fill="#c8f4ff")
        d.point((6, 7), fill="#ffffff")
        d.point((9, 9), fill="#a8e0ff")
        d.ellipse([5, 11, 9, 14], fill="#2a7aa8")

    @icon("yinye")
    def _(d):
        d.rectangle([5, 5, 10, 13], fill="#c8eef8", outline="#2a6a8a")
        d.rectangle([6, 2, 9, 5], fill="#7a5a2a")
        d.rectangle([6, 8, 9, 11], fill="#58c8ff")
        d.rectangle([6, 8, 7, 11], fill="#ff5a4a")
        d.point((8, 9), fill="#ffffff")

    @icon("binghuo_pill")
    def _(d):
        d.ellipse([3, 3, 12, 12], fill="#f0d86a", outline="#7a5210")
        d.arc([4, 4, 11, 11], 180, 360, fill="#58c8ff")
        d.arc([4, 4, 11, 11], 0, 180, fill="#ff6a4a")
        d.ellipse([6, 5, 9, 8], fill="#fff8e0")
        d.point((7, 6), fill="#ffffff")

    box_defs = {
        "bonebox_1": ("#5a9a6a", "#1e3a26", "#8ad89a", "#7ae0a0"),
        "bonebox_2": ("#4a7ac8", "#16284a", "#8ac0ff", "#7ae0ff"),
        "bonebox_3": ("#8a5ad8", "#2a1650", "#c89aff", "#d8a0ff"),
        "bonebox_4": ("#d88a3a", "#5a2a10", "#ffd07a", "#ff9a4a"),
    }
    for name, (main, dark, light, gem) in box_defs.items():
        def make_box(main=main, dark=dark, light=light, gem=gem):
            return lambda d: draw_box(d, main, dark, light, gem)
        icons[name] = make_box()

    # 魂骨 24 图标：part 0..5 × quality 1..4
    for part in range(6):
        for q in range(1, 5):
            main, dark, glow = QUALITY_BONE_COLORS[q]
            gem = PART_GEMS[part]
            def make_bone(main=main, dark=dark, glow=glow, gem=gem, part=part):
                def fn(d):
                    # 斜向骨骼
                    d.line([4, 11, 11, 4], fill=main, width=2)
                    d.line([4, 11, 11, 4], fill=glow, width=1)
                    for (cx, cy) in [(3, 10), (4, 12), (11, 3), (12, 5)]:
                        d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=main, outline=dark)
                    d.point((3, 9), fill=glow)
                    d.point((12, 4), fill=glow)
                    d.rectangle([7, 7, 8, 8], fill=gem)
                    if q == 4:
                        d.point((2, 13), fill="#ffd86a")
                        d.point((13, 2), fill="#ffd86a")
                    elif q == 3:
                        d.point((5, 13), fill=glow)
                        d.point((13, 6), fill=glow)
                return fn
            icons[f"soulbone_{part}_{q}"] = make_bone()

    for name, fn in icons.items():
        save_icon(name, fn)

    # snowball.json 覆盖
    snow_path = PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "snowball.json"
    snow = json.loads(snow_path.read_text(encoding="utf-8"))
    overrides = [o for o in snow.get("overrides", []) if 2300 <= o["predicate"]["custom_model_data"] < 2500 and o["predicate"]["custom_model_data"] not in (2201, 2214, 2215, 2216, 2217, 2218, 2219, 2220, 2221, 2222, 2231, 2232, 2233, 2234, 2235, 2236, 2237, 2238, 2239, 2240, 2241, 2242, 2243)]
    # 上面误删：仅移除 2300..2500 范围内旧覆盖（不含 22xx）
    overrides = [o for o in snow.get("overrides", []) if not (2300 <= o["predicate"]["custom_model_data"] < 2500)]
    mapping = {
        2301: "tm_xiujian", 2302: "tm_lihua", 2303: "tm_tanglian",
        2310: "tm_ziji", 2311: "tm_xuanyu", 2312: "tm_konghe", 2320: "tm_token",
        2330: "herb_common", 2331: "herb_bing", 2332: "herb_huo", 2333: "herb_shuixian",
        2334: "herb_wangchuan", 2335: "yinye", 2336: "binghuo_pill",
        2430: "bonebox_1", 2431: "bonebox_2", 2432: "bonebox_3", 2433: "bonebox_4",
    }
    for part in range(6):
        for q in range(1, 5):
            mapping[2400 + part * 4 + (q - 1)] = f"soulbone_{part}_{q}"
    for cmd, name in mapping.items():
        overrides.append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{name}"})
    overrides.sort(key=lambda o: o["predicate"]["custom_model_data"])
    cc = [o["predicate"]["custom_model_data"] for o in overrides]
    assert len(cc) == len(set(cc)), "snowball duplicate override"
    snow["overrides"] = overrides
    snow_path.write_text(json.dumps(snow, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # NPC / Boss 模型（amethyst_shard.json）
    new_models = {
        7043: ("npc_story_lou_gao", pal(
            skin="#e0b894", skin2="#8e664e", hair="#b8b0a8", hair2="#5a544c",
            top="#6a4426", top2="#3a2412", bottom="#3a2e22", bottom2="#1c1610",
            accent="#e0b040", accent2="#fff0a0", metal="#b8c0cc", metal2="#f4f8ff",
            glow="#ffb04a", eye="#4a3a2a", boots="#2e241a", wood="#5a3a22",
            blade="#c8d0dc", hilt="#c89a2a"),
            dict(hair_style="short", robe=False, female=False, shoulder=True, headgear="none", weapon="hammer", beard=True)),
        7044: ("npc_story_tangmen_keeper", pal(
            skin="#cfd8e8", skin2="#6a7890", hair="#26324a", hair2="#101828",
            top="#22324e", top2="#101a30", bottom="#18243a", bottom2="#0a101c",
            accent="#c8a858", accent2="#fff0a0", metal="#a8bccc", metal2="#f4fcff",
            glow="#7ae8ff", eye="#6ae8ff", cape="#141e32", cape2="#0a101c",
            wood="#4a3a26", blade="#d8e8f4", hilt="#c8a858"),
            dict(hair_style="long", robe=True, female=False, shoulder=True, cape="#141e32",
                 headgear="hat", weapon="staff")),
        7045: ("npc_story_dugu_garden", pal(
            skin="#e4d8c0", skin2="#8a7a5c", hair="#7a9a6a", hair2="#384c30",
            top="#2e5a3e", top2="#163020", bottom="#1e3a2a", bottom2="#0c1c12",
            accent="#a8d860", accent2="#e8ffb0", metal="#9ab8a0", metal2="#f0fff4",
            glow="#8ae85a", eye="#a8e86a", cape="#142a1e", cape2="#0a140e",
            wood="#3a5a3a", gem="#8ae85a"),
            dict(hair_style="long", robe=True, female=False, shoulder=False, cape="#142a1e",
                 headgear="none", weapon="staff")),
        7050: ("boss_tangmen_puppet", pal(
            skin="#b8a888", skin2="#5a4c38", hair="#3a3228", hair2="#16120c",
            top="#4a3a2a", top2="#241c12", bottom="#2a2218", bottom2="#12100a",
            accent="#e8b84a", accent2="#fff0a0", metal="#c8b070", metal2="#fff4c8",
            glow="#ff8a3a", eye="#ff7a3a", blade="#d8c890", hilt="#8a5a2a", gem="#ff8a3a"),
            dict(hair_style="short", robe=False, female=False, shoulder=True,
                 headgear="helmet", weapon="blade")),
    }
    am_path = PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
    am = json.loads(am_path.read_text(encoding="utf-8"))
    am["overrides"] = [o for o in am.get("overrides", []) if o["predicate"]["custom_model_data"] not in set(list(new_models.keys()) + [7051])]
    for cmd, (key, p, opts) in new_models.items():
        m = rp_entities.humanoid(key, p, **opts)
        m.save()
        am["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{key}"})
    am["overrides"].append({"predicate": {"custom_model_data": 7051}, "model": "douluo:item/sb_xuanbing_snake_emperor"})
    am["overrides"].sort(key=lambda o: o["predicate"]["custom_model_data"])
    acc = [o["predicate"]["custom_model_data"] for o in am["overrides"]]
    assert len(acc) == len(set(acc)), "amethyst duplicate override"
    am_path.write_text(json.dumps(am, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    pm = PACK_ROOT / "pack.mcmeta"
    pm.write_text(json.dumps({
        "pack": {
            "pack_format": 15,
            "description": "§6斗罗大陆 V1.3.0 玩法资源包 §7· 唐门秘境 / 唐门工坊与魂骨系统 / 魂骨与暗器图标 / 楼高·守碑人·独孤博 NPC 与机关傀·冰火毒蛟模型"
        }
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("icons:", len(icons), "snowball overrides:", len(overrides), "amethyst overrides:", len(acc))


if __name__ == "__main__":
    main()