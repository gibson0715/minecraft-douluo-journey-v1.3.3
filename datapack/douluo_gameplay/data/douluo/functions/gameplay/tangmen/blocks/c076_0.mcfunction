# Chunk 1, -4 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill 21 -17 -61 21 -17 -60 minecraft:cobblestone replace minecraft:grass_block
fill 20 -17 -60 20 -17 -60 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 22 -17 -60 22 -17 -60 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 21 -17 -59 21 -17 -59 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 21 -16 -61 21 -16 -59 minecraft:cobblestone keep
fill 18 -13 -64 20 -12 -64 minecraft:oak_leaves[persistent=true] keep
fill 26 -11 -64 28 -10 -64 minecraft:spruce_leaves[persistent=true] keep
setblock 29 -11 -64 minecraft:spruce_leaves[persistent=true] keep
setblock 25 -10 -64 minecraft:spruce_leaves[persistent=true] keep
scoreboard players add #tm_slice dl_tmp 1
