# -*- coding: utf-8 -*-
import re, io
from pathlib import Path
root = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay")
# 1) choose_N -> grant ids
for i in range(1,6):
    t = (root/"awaken"/f"choose_{i}.mcfunction").read_text(encoding="utf-8")
    ids = re.findall(r"grant_(\d+)", t)
    print("choose", i, "->", ids)
# 2) grant_N consistency of initial items
for i in range(1,17):
    t = (root/"awaken"/f"grant_{i}.mcfunction").read_text(encoding="utf-8")
    flags = [("徽章" if "CustomModelData:2211" in t else ""), ("药剂" if "CustomModelData:2214" in t else ""), ("猎魂令" if "CustomModelData:2212" in t else "")]
    idset = re.search(r"dl_wuhun (\d+)", t).group(1)
    if i != int(idset) or not all(flags):
        print("grant anomaly", i, idset, flags)
# 3) reward amounts per boss
print("--- rewards")
for p in sorted((root/"boss").glob("reward_*.mcfunction")):
    t = p.read_text(encoding="utf-8")
    nums = re.findall(r"scoreboard players set #g dl_tmp (\d+)", t), re.findall(r"scoreboard players set #c dl_tmp (\d+)", t)
    rings = re.findall(r"CustomModelData:(210\d)", t)
    bones = re.findall(r"bone_shard|魂骨碎片", t)
    print(p.stem, "gold", nums[0], "crys", nums[1], "ringCMD", rings, "boneShardMentions", len(bones))
