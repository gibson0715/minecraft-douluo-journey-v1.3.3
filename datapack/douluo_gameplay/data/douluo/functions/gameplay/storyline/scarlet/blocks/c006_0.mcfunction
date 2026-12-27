# Chunk -1, -1 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill -16 -21 -16 -16 -21 -16 minecraft:polished_blackstone_wall replace minecraft:polished_blackstone
fill -2 -21 -16 -1 -21 -5 minecraft:red_nether_bricks replace minecraft:polished_blackstone
fill -4 -21 -4 -1 -21 -1 minecraft:crying_obsidian replace minecraft:polished_blackstone
fill -16 -21 -2 -5 -21 -1 minecraft:red_nether_bricks replace minecraft:polished_blackstone
fill -16 -20 -16 -16 -16 -16 minecraft:polished_blackstone_wall keep
fill -3 -20 -3 -1 -20 -1 minecraft:polished_blackstone_bricks keep
setblock -16 -15 -16 minecraft:redstone_lamp keep
setblock -16 -14 -16 minecraft:fire keep
scoreboard players add #sc_slice dl_tmp 1
