# -*- coding: utf-8 -*-
"""生成 v9 资源包 Douluo_Gameplay：16 武魂 3D 精模 + 4 魂兽 Boss 模型 + 物品图标 + 原创音效 + 覆盖模型 + 中文语言。"""
import json
import shutil
import zipfile
from pathlib import Path

from rp_core import (PACK_ROOT, MODEL_DIR, TEX_DIR, draw_coin, draw_potion, draw_ring, draw_scroll, draw_gem, draw_bone,
                     draw_herb, draw_bolt, draw_shulker_ring, draw_shell, draw_badge, draw_hunt_token, draw_gold_coin,
                     draw_silver_coin, draw_copper_coin, save_icon, new_icon)
from rp_wuhun import WUHUN_BUILDERS, build_wuhun_models
from rp_boss import BOSS_BUILDERS, build_boss_models
from rp_sounds import gen_all
from dl_data import COMMON_ITEMS, RING_TIERS, SKILL_TOKEN_CMD, BOSS_BEASTS, WUHUN

HERE = Path(__file__).resolve().parent
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
OLD_REGION_ZIP = PROFILE / "resourcepacks" / "Douluo_Region_Names.zip"

if PACK_ROOT.exists():
    shutil.rmtree(PACK_ROOT)
(PACK_ROOT / "assets" / "douluo").mkdir(parents=True)
(PACK_ROOT / "assets" / "minecraft" / "models" / "item").mkdir(parents=True)
(PACK_ROOT / "assets" / "douluo" / "lang").mkdir(parents=True)
(PACK_ROOT / "assets" / "douluo" / "textures" / "item").mkdir(parents=True)
(PACK_ROOT / "assets" / "douluo" / "models" / "item").mkdir(parents=True)

(PACK_ROOT / "pack.mcmeta").write_text(json.dumps({
    "pack": {"pack_format": 15, "description": "§6斗罗大陆 v13 玩法资源包 §7· S级武魂/魂兽/NPC 3D 精模 / 实体特效 / 元素铠甲 / 原创音效"}
}, ensure_ascii=False, indent=2), encoding="utf-8")

# 1. 3D 模型
build_wuhun_models()
build_boss_models()

# 2. 物品图标
ICONS = {
    "ring_1": draw_ring((238, 238, 245), (200, 220, 255)),
    "ring_2": draw_ring((255, 220, 80), (255, 245, 180)),
    "ring_3": draw_ring((170, 90, 240), (230, 190, 255)),
    "ring_4": draw_ring((50, 45, 65), (150, 110, 220)),
    "ring_5": draw_ring((225, 55, 55), (255, 190, 120)),
    "coin_gold": draw_gold_coin(),
    "coin_silver": draw_silver_coin(),
    "coin_copper": draw_copper_coin(),
    "power_potion": draw_potion((70, 140, 240)),
    "heal_potion": draw_potion((230, 70, 80)),
    "antidote": draw_potion((70, 200, 90)),
    "ring_crystal": draw_gem((80, 210, 240), (220, 250, 255)),
    "bone_shard": draw_bone(),
    "storage_ring": draw_shulker_ring(),
    "hunt_token": draw_hunt_token(),
    "badge": draw_badge(),
    "tangmen_bolt": draw_bolt(),
    "fairy_herb": draw_herb(),
    "awaken_stone": draw_gem((150, 100, 235), (235, 220, 255)),
    "skill_1": draw_scroll((220, 70, 60), (255, 220, 120)),
    "skill_2": draw_scroll((70, 130, 230), (160, 230, 255)),
    "skill_3": draw_scroll((70, 190, 110), (210, 255, 190)),
    "skill_4": draw_scroll((230, 180, 60), (255, 245, 180)),
    "bounty_order": draw_scroll((200, 60, 50), (255, 220, 120)),
    "soul_bone": draw_gem((90, 220, 240), (230, 252, 255)),
    "boss_token": draw_badge(),
}
for name, img in ICONS.items():
    save_icon(img, name)

# 3. 覆盖模型 snowball.json / amethyst_shard.json
snow_overrides = []
for i in range(1, 17):
    snow_overrides.append({"predicate": {"custom_model_data": 1000 + i}, "model": f"douluo:item/wuhun_{i}"})
for tier, _name, _color, cmd in RING_TIERS:
    snow_overrides.append({"predicate": {"custom_model_data": int(cmd)}, "model": f"douluo:item/ring_{tier}"})
for key, info in COMMON_ITEMS.items():
    snow_overrides.append({"predicate": {"custom_model_data": info[1]}, "model": f"douluo:item/{info[5]}"})
for slot, cmd in SKILL_TOKEN_CMD.items():
    snow_overrides.append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/skill_{slot}"})
for b in BOSS_BEASTS:
    snow_overrides.append({"predicate": {"custom_model_data": b["cmd"]}, "model": f"douluo:item/boss_{b['id']}"})
# 悬赏令 / 魂骨 / Boss 挑战令
snow_overrides.append({"predicate": {"custom_model_data": 2221}, "model": "douluo:item/bounty_order"})
snow_overrides.append({"predicate": {"custom_model_data": 2222}, "model": "douluo:item/soul_bone"})
for code in range(2231, 2244):
    snow_overrides.append({"predicate": {"custom_model_data": code}, "model": "douluo:item/boss_token"})

# 注意：1.20.1 的 custom_model_data 覆盖是「阈值 >= 且靠后者优先」，必须升序排列，否则高编号会被低编号覆盖
snow_overrides.sort(key=lambda o: o["predicate"]["custom_model_data"])
base_snow = {
    "parent": "minecraft:item/generated",
    "textures": {"layer0": "minecraft:item/snowball"},
    "overrides": snow_overrides,
}
(PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "snowball.json").write_text(
    json.dumps(base_snow, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

amethyst_overrides = [{"predicate": {"custom_model_data": 1000 + i}, "model": f"douluo:item/wuhun_{i}"} for i in range(1, 17)]
for b in BOSS_BEASTS:
    amethyst_overrides.append({"predicate": {"custom_model_data": b["cmd"]}, "model": f"douluo:item/boss_{b['id']}"})
amethyst_overrides.sort(key=lambda o: o["predicate"]["custom_model_data"])  # 同上：必须升序
base_amethyst = {
    "parent": "minecraft:item/generated",
    "textures": {"layer0": "minecraft:item/amethyst_shard"},
    "overrides": amethyst_overrides,
}
(PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json").write_text(
    json.dumps(base_amethyst, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

# 4. 原创音效
sound_names = gen_all()

# 5. 中文语言：保留原 Douluo_Region_Names 的群系名，并追加玩法文本
lang = {}
if OLD_REGION_ZIP.exists():
    with zipfile.ZipFile(OLD_REGION_ZIP) as z:
        for n in z.namelist():
            if n.endswith("zh_cn.json"):
                lang.update(json.loads(z.read(n).decode("utf-8")))
for w in WUHUN:
    lang[f"item.douluo.wuhun_{w['id']}"] = w["name"]
    lang[f"item.douluo.wuhun_{w['id']}.desc"] = w["desc"]
for b in BOSS_BEASTS:
    lang[f"entity.douluo.boss_{b['id']}"] = b["name"]
lang.update({
    "itemGroup.douluo": "斗罗大陆",
    "item.douluo.skill_token": "魂技令牌",
    "subtitles.douluo.ring_absorb": "魂环融入体内",
    "subtitles.douluo.possess": "武魂附体",
    "subtitles.douluo.true_body": "武魂真身降临",
    "subtitles.douluo.skill_cast": "魂技释放",
    "subtitles.douluo.skill_metal": "金系魂技",
    "subtitles.douluo.skill_lightning": "雷系魂技",
    "subtitles.douluo.skill_fire": "火系魂技",
    "subtitles.douluo.skill_holy": "神圣魂技",
    "subtitles.douluo.skill_nature": "自然系魂技",
    "subtitles.douluo.skill_poison": "毒系魂技",
    "subtitles.douluo.skill_shadow": "暗影魂技",
    "subtitles.douluo.skill_support": "辅助魂技",
    "subtitles.douluo.skill_food": "食物系魂技",
    "subtitles.douluo.skill_agile": "敏攻魂技",
    "subtitles.douluo.boss_roar_ape": "泰坦巨猿咆哮",
    "subtitles.douluo.boss_roar_dragon": "天青牛蟒怒吼",
    "subtitles.douluo.boss_roar_whale": "深海魔鲸王长鸣",
    "subtitles.douluo.boss_roar_scorpion": "冰碧帝皇蝎嘶鸣",
    "subtitles.douluo.shalu_ambient": "杀戮之都阴风",
})
(PACK_ROOT / "assets" / "douluo" / "lang" / "zh_cn.json").write_text(json.dumps(lang, ensure_ascii=False, indent=1), encoding="utf-8")

print("resourcepack built at", PACK_ROOT)
print("wuhun models:", len(WUHUN_BUILDERS), "boss models:", len(BOSS_BUILDERS), "icons:", len(ICONS), "sounds:", len(sound_names))
print("snowball overrides:", len(snow_overrides), "amethyst overrides:", len(amethyst_overrides))

# 6. v11：追加实体特效、兽武魂铠甲与面板武魂立绘
import gen_fx_assets
gen_fx_assets.gen_portraits()
gen_fx_assets.gen_fx()
gen_fx_assets.gen_armor()
gen_fx_assets.register_overrides()

# 7. v13：魂兽 / 剧情 NPC / 杀戮竞技场对手 S 级 3D 模型，并追加 amethyst_shard 覆盖
import rp_entities
entity_models = rp_entities.build_all()
amethyst_path = PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
amethyst_data = json.loads(amethyst_path.read_text(encoding="utf-8"))
existing = {o["predicate"]["custom_model_data"] for o in amethyst_data["overrides"]}
for cmd, key in sorted(entity_models.items()):
    if cmd not in existing:
        amethyst_data["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{key}"})
# 兽形剧情 NPC 7020~7023 复用 4 大 Boss 模型；4005 为比比东 Boss 专用立绘模型
for cmd, boss_key in [(7020, "boss_1"), (7021, "boss_2"), (7022, "boss_4"), (7023, "boss_3"), (4005, "npc_bi_dong")]:
    if cmd not in existing:
        amethyst_data["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{boss_key}"})
amethyst_path.write_text(json.dumps(amethyst_data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("v13 entity models:", len(entity_models), "amethyst overrides total:", len(amethyst_data["overrides"]))

# 8. v17：Boss 专属魂技特效（CMD 5600~5738）与六翼天使圣剑/金羽（5750/5751）
import gen_boss_fx
gen_boss_fx.build_all()