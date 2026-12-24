# -*- coding: utf-8 -*-
"""v17 校验：资源包 bfx 资源 / amethyst_shard 覆盖表 / 关键模型是否存在。"""
import json
import os
from pathlib import Path

RP = Path(r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay")
m = json.loads((RP / "assets/minecraft/models/item/amethyst_shard.json").read_text(encoding="utf-8"))
ov = m["overrides"]
cmds = [o["predicate"]["custom_model_data"] for o in ov]
print("overrides", len(ov), "unique", len(set(cmds)), "dups", [c for c in set(cmds) if cmds.count(c) > 1][:10])
d = dict(zip(cmds, [o["model"] for o in ov]))
for c in (1006, 4005, 5600, 5609, 5709, 5729, 5739, 5750, 5751, 7012):
    print(c, d.get(c))
bfx = list((RP / "assets/douluo/models/item").glob("bfx_*.json"))
bft = list((RP / "assets/douluo/textures/item").glob("bfx_*.png"))
print("bfx models", len(bfx), "bfx textures", len(bft))
need = ["wuhun_6.json", "npc_bi_dong.json", "npc_qian_renxue.json", "boss_1.json", "fx_armor.json", "fx_slash_6.json"]
print({n: (RP / "assets/douluo/models/item" / n).exists() for n in need})
print("total files", sum(len(f) for _, _, f in os.walk(RP)))
missing = [c for c in cmds if 5600 <= c <= 5799 and not
           (RP / "assets/douluo/models/item" / (d[c].split("/")[-1] + ".json")).exists()]
print("missing bfx models", missing)
missing_tex = [c for c in cmds if 5600 <= c <= 5799 and not
               (RP / "assets/douluo/textures/item" / (d[c].split("/")[-1].replace("bfx_", "bfx_") + ".png")).exists()]
print("missing bfx textures (by model name)", missing_tex[:8], len(missing_tex))