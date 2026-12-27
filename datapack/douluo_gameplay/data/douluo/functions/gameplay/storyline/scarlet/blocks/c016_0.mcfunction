# Chunk 0, 0 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill 0 -21 0 4 -21 4 minecraft:crying_obsidian replace minecraft:polished_blackstone
fill 5 -21 0 15 -21 2 minecraft:red_nether_bricks replace minecraft:polished_blackstone
fill 0 -21 5 2 -21 15 minecraft:red_nether_bricks replace minecraft:polished_blackstone
setblock 0 -20 0 minecraft:redstone_lamp keep
fill 1 -20 0 3 -20 3 minecraft:polished_blackstone_bricks keep
fill 0 -20 1 0 -20 3 minecraft:polished_blackstone_bricks keep
scoreboard players add #sc_slice dl_tmp 1
