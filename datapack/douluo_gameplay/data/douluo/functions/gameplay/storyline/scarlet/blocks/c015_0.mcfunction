# Chunk 1, 1 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill 16 -21 16 16 -21 16 minecraft:polished_blackstone_wall replace minecraft:polished_blackstone
fill 17 -21 16 22 -21 17 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 16 -21 17 16 -21 22 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 17 -21 18 21 -21 18 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 17 -21 19 20 -21 19 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 17 -21 20 19 -21 20 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 17 -21 21 18 -21 21 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 17 -21 22 17 -21 22 minecraft:polished_blackstone_bricks replace minecraft:polished_blackstone
fill 16 -20 16 16 -16 16 minecraft:polished_blackstone_wall keep
setblock 16 -15 16 minecraft:redstone_lamp keep
setblock 16 -14 16 minecraft:fire keep
scoreboard players add #sc_slice dl_tmp 1
