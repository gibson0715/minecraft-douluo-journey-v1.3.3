# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import probe_v35_anvil as P
world = Path(sys.argv[1]); dim = "overworld"
cases = [
    ("qibao", "overworld", 598, 84, -1694, [(601,84,-1698),(595,84,-1698)], 8),
    ("pope", "overworld", 3584, 101, 896, [(3584,101,893)], 8),
    ("haishen", "overworld", -3844, 118, 227, [(-3850,118,232)], 8),
    ("ice", "overworld", 2204, 92, -3198, [(2196,92,-3196)], 8),
    ("shalu", "slaughter_city", -246, 40, 257, [(-250,40,257)], 8),
    ("gate", "overworld", -491, 68, 670, [(-490,68,665)], 8),
]
for name, dim, cx, cy, cz, avoids, r in cases:
    print("====", name)
    out = []
    for dx in range(-r, r+1):
        for dz in range(-r, r+1):
            if dx*dx+dz*dz > r*r: continue
            x, z = cx+dx, cz+dz
            if any((x-ax)**2+(z-az)**2 <= 30 for ax,ay,az in avoids): continue
            b0 = P.get_block(world, dim, x, cy, z)
            b1 = P.get_block(world, dim, x, cy+1, z)
            bb = P.get_block(world, dim, x, cy-1, z)
            ok = any(k in bb for k in ("grass_block","dirt_path","coarse_dirt","stone_bricks","oak_planks","cobblestone","andesite","tiles","marble","blackstone","deepslate","stone"))
            if b0 == "minecraft:air" and b1 == "minecraft:air" and ok:
                out.append((abs(dx)+abs(dz), x, z, bb))
    out.sort()
    for _, x, z, bb in out[:8]:
        print(f"({x},{cy},{z}) dx={x-cx} dz={z-cz} below={bb}")