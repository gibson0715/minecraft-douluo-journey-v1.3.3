# -*- coding: utf-8 -*-
"""V1.3.0 增量（金币栏 / 商城 / 魂导器）资源包：
- 5 档魂导器物品图标（soultool_1..5）+ item 模型 + snowball.json CMD 2450..2454 映射
- 两位商人 NPC 3D 模型（钱通 7046 / 墨衡 7047）+ amethyst_shard.json 映射
- pack.mcmeta 描述更新
"""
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


def save_icon(name, draw_fn):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    draw_fn(d)
    img.save(ICON_DIR / f"{name}.png")
    (MODEL_DIR / f"{name}.json").write_text(json.dumps({
        "parent": "minecraft:item/generated",
        "textures": {"layer0": f"douluo:item/{name}"}
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def draw_pouch(d, main, dark, light, tie, shadow=None):
    """通用束口袋：圆鼓袋身 + 收口系带 + 流苏。"""
    shadow = shadow or dark
    # 袋底阴影
    d.ellipse([2, 8, 13, 14], fill=shadow)
    # 袋身
    d.ellipse([2, 7, 13, 13], fill=main, outline=dark)
    d.ellipse([3, 8, 9, 12], fill=light)
    # 收口
    d.rectangle([5, 4, 10, 7], fill=main, outline=dark)
    d.line([4, 7, 11, 7], fill=tie)
    d.line([5, 8, 10, 8], fill=tie)
    # 系带结与流苏
    d.rectangle([7, 4, 8, 5], fill=tie)
    d.line([8, 5, 11, 3], fill=tie)
    d.line([8, 5, 12, 6], fill=tie)
    d.line([10, 6, 11, 10], fill=tie)
    # 褶皱
    d.point((4, 10), fill=dark)
    d.point((11, 10), fill=dark)
    d.line([6, 11, 9, 11], fill=dark)


def draw_moon(d, x, y, col="#f8f4c8", glow="#bfe8ff"):
    """小弯月：右侧挖空。"""
    d.ellipse([x - 1, y - 1, x + 3, y + 3], fill=col, outline=glow)
    d.ellipse([x, y - 1, x + 3, y + 2], fill=(0, 0, 0, 0))


def main():
    # ---------------- 魂导器图标 ----------------
    def icon_tool_1(d):  # 明月囊：素白/月蓝小囊，月牙纹
        draw_pouch(d, "#dfeaf8", "#5a7aa8", "#f8fcff", "#8ab8e8", "#b8cce4")
        d.arc([4, 8, 11, 14], 200, 340, fill="#7aa8d8")
        draw_moon(d, 9, 2, "#fff8c0", "#9cc8f0")
        d.point((3, 13), fill="#fff8c0")

    def icon_tool_2(d):  # 乾坤袋：棕金锦袋，乾坤双鱼纹
        draw_pouch(d, "#b0783a", "#4a2a12", "#e0b06a", "#f0d060", "#8a5a2a")
        d.ellipse([5, 9, 10, 12], outline="#3a2210")
        d.point((6, 10), fill="#fff0a0")
        d.point((9, 11), fill="#fff0a0")
        d.point((8, 6), fill="#ffe070")

    def icon_tool_3(d):  # 百宝锦囊：青蓝织锦 + 金线 + 红宝珠
        draw_pouch(d, "#2e8a9a", "#124a5a", "#7ae0e8", "#ffd86a", "#1a6a7a")
        for x, y in [(4, 11), (6, 9), (8, 12), (10, 10), (11, 12), (5, 12)]:
            d.point((x, y), fill="#ffd86a")
        d.point((7, 4), fill="#ffe890")
        d.ellipse([7, 3, 8, 4], fill="#ff6a6a")
        draw_moon(d, 11, 2, "#fff8c0", "#7ae0e8")

    def icon_tool_4(d):  # 瀚海乾坤囊：深海蓝紫 + 浪纹 + 乾坤珠
        draw_pouch(d, "#3a3a9a", "#16164a", "#7a8ae8", "#e8d070", "#25256a")
        for y, col in ((10, "#8ad8ff"), (11, "#58b8e8"), (12, "#3a8ac8")):
            d.line([4, y, 6, y - 1], fill=col)
            d.line([6, y - 1, 8, y], fill=col)
            d.line([8, y, 10, y - 1], fill=col)
            d.line([10, y - 1, 12, y], fill=col)
        d.ellipse([7, 8, 9, 10], fill="#c8f4ff", outline="#2a5a9a")
        d.point((7, 9), fill="#ffffff")
        d.point((7, 4), fill="#ffe890")

    def icon_tool_5(d):  # 二十四桥明月夜：金白流光锦囊 + 玉桥 + 双月 + 星辉
        draw_pouch(d, "#f0e0b0", "#8a6a2a", "#fff8e0", "#ffd86a", "#c8a85a")
        # 玉桥（拱桥）
        d.arc([3, 8, 13, 15], 180, 360, fill="#58c8e8")
        d.line([3, 12, 5, 10], fill="#a8f0ff")
        d.line([5, 10, 8, 9], fill="#a8f0ff")
        d.line([8, 9, 11, 10], fill="#a8f0ff")
        d.line([11, 10, 13, 12], fill="#a8f0ff")
        # 明月与星
        draw_moon(d, 10, 1, "#fff8c0", "#ffd86a")
        d.point((3, 2), fill="#fff8c0")
        d.point((5, 3), fill="#ffffff")
        d.point((2, 5), fill="#ffe890")
        d.point((7, 2), fill="#fff8c0")
        d.point((12, 5), fill="#ffffff")
        d.point((4, 6), fill="#ffd86a")
        d.point((12, 8), fill="#a8f0ff")

    tool_icons = [
        ("soultool_1", icon_tool_1),
        ("soultool_2", icon_tool_2),
        ("soultool_3", icon_tool_3),
        ("soultool_4", icon_tool_4),
        ("soultool_5", icon_tool_5),
    ]
    for name, fn in tool_icons:
        save_icon(name, fn)

    # snowball.json：注册 2450..2454
    snow_path = PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "snowball.json"
    snow = json.loads(snow_path.read_text(encoding="utf-8"))
    snow["overrides"] = [o for o in snow.get("overrides", [])
                         if not (2450 <= o["predicate"]["custom_model_data"] <= 2454)]
    for i, (name, _) in enumerate(tool_icons):
        snow["overrides"].append({"predicate": {"custom_model_data": 2450 + i},
                                  "model": f"douluo:item/{name}"})
    snow["overrides"].sort(key=lambda o: o["predicate"]["custom_model_data"])
    sc = [o["predicate"]["custom_model_data"] for o in snow["overrides"]]
    assert len(sc) == len(set(sc)), "snowball duplicate override"
    snow_path.write_text(json.dumps(snow, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # ---------------- 商人 NPC 模型 ----------------
    new_models = {
        # 钱通：万宝商会掌柜，金褐锦袍、圆帽、富贵气派
        7046: ("npc_story_mat_merchant", pal(
            skin="#e8c09a", skin2="#9a7250", hair="#4a3a2a", hair2="#221810",
            top="#7a4a22", top2="#3a200c", bottom="#3a2a1a", bottom2="#1c140a",
            accent="#f0c84a", accent2="#fff4b0", metal="#e0b050", metal2="#fff4c8",
            glow="#ffd86a", eye="#3a2a1a", boots="#2a1e12", cape="#6a1e1e", cape2="#3a0e0e",
            wood="#5a3a22", gem="#ffd86a"),
            dict(hair_style="short", robe=True, female=False, shoulder=False, cape="#6a1e1e",
                 headgear="hat", weapon="none", beard=False)),
        # 墨衡：魂导器阁主，深紫靛蓝长袍、银发、魂导蓝光
        7047: ("npc_story_tool_merchant", pal(
            skin="#e0d0c0", skin2="#8a7a70", hair="#c8ccd8", hair2="#6a7088",
            top="#3a2a6a", top2="#1a103a", bottom="#221a44", bottom2="#100a22",
            accent="#8ad8ff", accent2="#e8fbff", metal="#a8b8d8", metal2="#f0f8ff",
            glow="#6ad8ff", eye="#6ae8ff", boots="#1a1434", cape="#22164a", cape2="#0e0824",
            wood="#3a2a5a", gem="#6ad8ff", blade="#c8d8f0", hilt="#8ad8ff"),
            dict(hair_style="long", robe=True, female=False, shoulder=True, cape="#22164a",
                 headgear="none", weapon="none", beard=False)),
    }
    am_path = PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
    am = json.loads(am_path.read_text(encoding="utf-8"))
    am["overrides"] = [o for o in am.get("overrides", [])
                       if o["predicate"]["custom_model_data"] not in new_models]
    for cmd, (key, p, opts) in new_models.items():
        m = rp_entities.humanoid(key, p, **opts)
        m.save()
        am["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{key}"})
    am["overrides"].sort(key=lambda o: o["predicate"]["custom_model_data"])
    ac = [o["predicate"]["custom_model_data"] for o in am["overrides"]]
    assert len(ac) == len(set(ac)), "amethyst duplicate override"
    am_path.write_text(json.dumps(am, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # ---------------- pack.mcmeta ----------------
    pm = PACK_ROOT / "pack.mcmeta"
    pm.write_text(json.dumps({
        "pack": {
            "pack_format": 15,
            "description": "§6斗罗大陆 V1.3.0 玩法资源包 §7· 唐门秘境 / 唐门工坊与魂骨系统 / 魂骨与暗器图标 / 楼高·守碑人·独孤博 NPC 与机关傀·冰火毒蛟模型 / 金币栏商城与五档魂导器图标 / 商人钱通·墨衡 NPC 模型"
        }
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("soultool icons:", len(tool_icons), "snowball overrides:", len(sc), "amethyst overrides:", len(ac))
    print("2450..2454 mapped:", all(c in sc for c in range(2450, 2455)))
    print("7046/7047 mapped:", 7046 in ac, 7047 in ac)


if __name__ == "__main__":
    main()