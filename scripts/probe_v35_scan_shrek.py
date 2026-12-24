# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import probe_v35_anvil as P
world = Path(sys.argv[1])
old = [(-490,68,665),(-487,68,664),(-483,68,661),(-485,68,658),(-494,68,664),(-496,68,661),(-492,68,657),(-487,68,657)]
cx, cy, cz, r = -491, 68, 661, 15
out = []
for dx in range(-r, r+1):
    for dz in range(-6, r+1):
        if dx*dx+dz*dz > r*r or dz < -2: continue
        x, z = cx+dx, cz+dz
        if min((x-ox)**2+(z-oz)**2 for ox,oy,oz in old) <= 25: continue
        b0 = P.get_block(world, "overworld", x, cy, z)
        b1 = P.get_block(world, "overworld", x, cy+1, z)
        bb = P.get_block(world, "overworld", x, cy-1, z)
        if b0 == "minecraft:air" and b1 == "minecraft:air" and any(k in bb for k in ("dirt_path","grass_block","coarse_dirt","stone_bricks","oak_planks","cobblestone","andesite")):
            out.append((abs(dx)+abs(dz), x, z, bb))
out.sort()
for _, x, z, bb in out[:20]:
    print(f"({x},{cy},{z}) dx={x-cx} dz={z-cz} below={bb}")