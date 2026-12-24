# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import probe_v35_anvil as P
world = Path(sys.argv[1])
for name, cx, cy, cz, r in [("xingdou", 712, 67, -56, 18), ("lake", 1966, 71, 422, 8)]:
    print("====", name)
    out = []
    for dx in range(-r, r+1):
        for dz in range(-r, r+1):
            if (dx*dx+dz*dz) > r*r: continue
            x, z = cx+dx, cz+dz
            b0 = P.get_block(world, "overworld", x, cy, z)
            b1 = P.get_block(world, "overworld", x, cy+1, z)
            bb = P.get_block(world, "overworld", x, cy-1, z)
            okbelow = any(k in bb for k in ("grass_block", "dirt_path", "coarse_dirt", "oak_planks", "stone_bricks", "andesite", "cobblestone", "gravel", "dirt"))
            if b0 == "minecraft:air" and b1 == "minecraft:air" and okbelow:
                out.append((abs(dx)+abs(dz), dx, dz, bb))
    out.sort()
    for _, dx, dz, bb in out[:15]:
        print(f"({cx+dx},{cy},{cz+dz}) dx={dx} dz={dz} below={bb}")