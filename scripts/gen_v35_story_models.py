# -*- coding: utf-8 -*-
"""v35：为《蚀魂暗线》新增 15 位剧情 NPC + 终章 Boss 蚀魂化身生成可注册的 3D 模型（CMD 7027~7042）。
只做增量：不重建旧模型与贴图，只向 amethyst_shard.json 按 CMD 升序追加/更新覆盖。"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rp_entities
from rp_core import PACK_ROOT

def pal(skin="#f0d4c0", skin2="#9a725c", hair="#3a2a22", hair2="#1a120e",
        top="#3a4a5a", top2="#1e2a36", bottom="#252a32", bottom2="#12161c",
        accent="#d8b050", accent2="#fff0a0", metal="#c8d0dc", metal2="#f8fbff",
        glow="#ffd04a", eye="#4a5a7a", eye2="#f0f4ff", cape=None, cape2=None,
        boots=None, boots2="#141418", blade=None, hilt=None, wood=None, gem=None,
        hair_style=None, top_style=None, bottom_style=None):
    d = dict(skin=skin, skin2=skin2, hair=hair, hair2=hair2, top=top, top2=top2,
             bottom=bottom, bottom2=bottom2, accent=accent, accent2=accent2,
             metal=metal, metal2=metal2, glow=glow, eye=eye, eye2=eye2)
    if cape: d["cape"] = cape
    if cape2: d["cape2"] = cape2
    if boots: d["boots"] = boots
    if boots2: d["boots2"] = boots2
    if blade: d["blade"] = blade
    if hilt: d["hilt"] = hilt
    if wood: d["wood"] = wood
    if gem: d["gem"] = gem
    if hair_style: d["hair_style"] = hair_style
    if top_style: d["top_style"] = top_style
    if bottom_style: d["bottom_style"] = bottom_style
    return d

STORY_MODELS = {
    7027: ("npc_story_bloody", pal(skin="#f4d4c0", hair="#7a1e28", hair2="#360a10",
                                   top="#6a1622", top2="#3a0a12", bottom="#2a1016", bottom2="#16080c",
                                   accent="#e8b84a", accent2="#fff0a0", metal="#d8b060",
                                   glow="#ff6a4a", eye="#e06a5a", wood="#5a3a22"),
          dict(hair_style="long", robe=True, female=True, headgear="none", weapon="none")),
    7028: ("npc_story_chief", pal(skin="#e6c4a4", skin2="#96705a", hair="#b8b0a0", hair2="#5a544a",
                                  top="#6a4a2a", top2="#3a2816", bottom="#3a2e20", bottom2="#1e1710",
                                  accent="#d0a050", eye="#4a3a2a", boots="#3a2a1a"),
          dict(hair_style="short", robe=True, female=False, shoulder=False, headgear="none", weapon="none", beard=True)),
    7029: ("npc_story_courier", pal(skin="#e8c8ac", skin2="#96705a", hair="#3a2a22", hair2="#1a120e",
                                    top="#5a2a26", top2="#2c1412", bottom="#2a1e1c", bottom2="#14100e",
                                    accent="#a83a2a", glow="#ff5a4a", eye="#5a3a2a", cape="#3a1a18"),
          dict(hair_style="short", robe=False, female=False, shoulder=True, cape="#3a1a18", headgear="hat", weapon="none")),
    7030: ("npc_story_watchman", pal(skin="#e4c4a8", skin2="#94705a", hair="#2a2a30", hair2="#121216",
                                     top="#26364e", top2="#141e30", bottom="#1a2234", bottom2="#0c121e",
                                     accent="#c8a858", metal="#a8b4c4", glow="#ffd86a", eye="#4a6a9a",
                                     cape="#1c283c", blade="#d8e0ec", hilt="#c8a858"),
          dict(hair_style="short", robe=True, female=False, shoulder=True, cape="#1c283c",
               headgear="hat", weapon="sword", beard=True)),
    7031: ("npc_story_teller", pal(skin="#ecd0b8", skin2="#98725c", hair="#4a3a2e", hair2="#221810",
                                   top="#5a3a4a", top2="#2e1c26", bottom="#2a2228", bottom2="#141016",
                                   accent="#e0b050", glow="#ffd86a", eye="#5a4a3a", wood="#6a4a2a", gem="#6ad8ff"),
          dict(hair_style="short", robe=True, female=False, shoulder=False, headgear="hat", weapon="book", glasses=True)),
    7032: ("npc_story_gatekeeper", pal(skin="#dcb896", skin2="#8e6a52", hair="#3a2a1e", hair2="#181008",
                                       top="#5a5a66", top2="#2c2c34", bottom="#2a2a32", bottom2="#131318",
                                       accent="#c88a3a", metal="#b8c0cc", glow="#ffcf6a", eye="#4a4a3a",
                                       wood="#5a3a22", blade="#d0d8e4"),
          dict(hair_style="short", robe=False, female=False, shoulder=True, headgear="helmet",
               weapon="staff", beard=True)),
    7033: ("npc_story_herbalist", pal(skin="#f8dcd0", skin2="#a07a64", hair="#4a3828", hair2="#201810",
                                      top="#4a8a5a", top2="#2a5638", bottom="#3a6a48", bottom2="#1a3524",
                                      accent="#f0d070", eye="#4a6a3a", boots="#3a5a3a"),
          dict(hair_style="bun", robe=True, female=True, shoulder=False, headgear="none", weapon="none")),
    7034: ("npc_story_warden", pal(skin="#d8b898", skin2="#8a664e", hair="#5a5a4a", hair2="#2a2a22",
                                   top="#3a4a32", top2="#1e2818", bottom="#2a2a22", bottom2="#141410",
                                   accent="#8aa060", glow="#b8e88a", eye="#5a6a3a", wood="#5a4026"),
          dict(hair_style="short", robe=True, female=False, shoulder=False, headgear="hat",
               weapon="staff", beard=True)),
    7035: ("npc_story_captain", pal(skin="#e4c4a4", skin2="#92705a", hair="#2a2a32", hair2="#121216",
                                    top="#2a3a5a", top2="#14203a", bottom="#1e2a40", bottom2="#0e1624",
                                    accent="#e0b040", metal="#d8e0ec", glow="#ffd86a", eye="#3a5a8a",
                                    cape="#16243c", blade="#e8eef8", hilt="#e0b040"),
          dict(hair_style="short", robe=False, female=False, shoulder=True, cape="#16243c",
               headgear="helmet", weapon="sword")),
    7036: ("npc_story_apothecary", pal(skin="#f8e0d2", skin2="#a67e68", hair="#3a2a2a", hair2="#181010",
                                       top="#d8f0e0", top2="#a8d0bc", bottom="#6aa88a", bottom2="#365e4c",
                                       accent="#e8c860", glow="#a8ffd0", eye="#4a8a6a", boots="#4a7a62"),
          dict(hair_style="long", robe=True, female=True, shoulder=False, headgear="tiara", weapon="none")),
    7037: ("npc_story_archivist", pal(skin="#e8ccb4", skin2="#96725c", hair="#2a2a3a", hair2="#12121c",
                                      top="#2a2a4a", top2="#14142c", bottom="#1a1a32", bottom2="#0c0c1c",
                                      accent="#c8b070", metal="#c8c8d8", glow="#d8c8ff", eye="#5a5a8a",
                                      wood="#4a3a2a", gem="#8ad0ff"),
          dict(hair_style="short", robe=True, female=False, shoulder=False, headgear="none",
               weapon="book", glasses=True)),
    7038: ("npc_story_servant", pal(skin="#d8bca4", skin2="#8c6c58", hair="#c8c8c0", hair2="#6a6a64",
                                    top="#5a5048", top2="#2e2924", bottom="#3a342e", bottom2="#1c1814",
                                    accent="#8a7a5a", eye="#4a423a", boots="#2a241e"),
          dict(hair_style="short", robe=True, female=False, shoulder=False, headgear="none", weapon="none", beard=True)),
    7039: ("npc_story_lampkeeper", pal(skin="#f4e0d4", skin2="#a4806c", hair="#2a5a9a", hair2="#102c52",
                                       top="#e8f4ff", top2="#b0d0ee", bottom="#3a7ab8", bottom2="#1c4470",
                                       accent="#ffd04a", metal="#f0f4ff", glow="#6ae8ff", eye="#4ac8ff",
                                       wood="#4a5a7a", gem="#8ae8ff"),
          dict(hair_style="long", robe=True, female=True, shoulder=False, headgear="tiara", weapon="staff")),
    7040: ("npc_story_scout", pal(skin="#f0d8c8", skin2="#9c7a66", hair="#e8eef8", hair2="#8a96ac",
                                  top="#dce8f4", top2="#9cb4cc", bottom="#3a4a6a", bottom2="#1c2638",
                                  accent="#6a9ad8", metal="#d8e4f0", glow="#a8e8ff", eye="#5a9ae8",
                                  cape="#e8f0fa", blade="#e8f4ff", hilt="#6a9ad8"),
          dict(hair_style="spiky", robe=False, female=True, shoulder=True, cape="#e8f0fa",
               headgear="none", weapon="blade")),
    7041: ("npc_story_spy", pal(skin="#d0b8a8", skin2="#84685a", hair="#1a1a22", hair2="#08080c",
                               top="#22222c", top2="#101016", bottom="#14141c", bottom2="#08080c",
                               accent="#9a2a3a", metal="#7a7a88", glow="#ff5a5a", eye="#ff5a5a",
                               cape="#16161e", blade="#a8a8b8", hilt="#9a2a3a"),
          dict(hair_style="short", robe=False, female=False, shoulder=True, cape="#16161e",
               headgear="hat", weapon="blade")),
    7042: ("npc_story_nightmare", pal(skin="#c8c0d4", skin2="#6a5a78", hair="#1a0e22", hair2="#08040c",
                                     top="#3a1228", top2="#1a0a18", bottom="#140e1c", bottom2="#08060c",
                                     accent="#c8203a", metal="#6a4a70", glow="#ff2a3a", eye="#ff3a4a",
                                     cape="#1a0a16", cape2="#08040a", blade="#c8c8dc", hilt="#c8203a",
                                     wood="#2a1424"),
          dict(hair_style="wild", robe=True, female=False, shoulder=True, cape="#1a0a16",
               headgear="horns", weapon="scythe")),
}

def main():
    amethyst_path = PACK_ROOT / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json"
    data = json.loads(amethyst_path.read_text(encoding="utf-8"))
    cmds = set(STORY_MODELS)
    data["overrides"] = [o for o in data.get("overrides", []) if o["predicate"]["custom_model_data"] not in cmds]
    for cmd, (key, p, opts) in STORY_MODELS.items():
        m = rp_entities.humanoid(key, p, **opts)
        m.save()
        data["overrides"].append({"predicate": {"custom_model_data": cmd}, "model": f"douluo:item/{key}"})
    data["overrides"].sort(key=lambda o: o["predicate"]["custom_model_data"])
    # 检查覆盖无重复 CMD
    cc = [o["predicate"]["custom_model_data"] for o in data["overrides"]]
    assert len(cc) == len(set(cc)), "duplicate CMD overrides!"
    amethyst_path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("story models built:", len(STORY_MODELS), "amethyst overrides:", len(data["overrides"]), "max CMD:", max(cc))

if __name__ == "__main__":
    main()