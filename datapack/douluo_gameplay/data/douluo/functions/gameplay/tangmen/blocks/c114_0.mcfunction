# Chunk 5, -3 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill 82 -17 -34 82 -17 -34 minecraft:cobblestone replace minecraft:grass_block
fill 81 -17 -33 81 -17 -33 minecraft:cobblestone replace minecraft:grass_block
fill 82 -17 -33 82 -17 -33 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 83 -17 -33 83 -17 -33 minecraft:stone replace minecraft:grass_block
setblock 82 -16 -34 minecraft:mossy_cobblestone keep
setblock 83 -16 -33 minecraft:mossy_cobblestone keep
fill 80 -13 -41 80 -13 -38 minecraft:oak_leaves[persistent=true] keep
fill 80 -12 -40 80 -12 -37 minecraft:oak_leaves[persistent=true] keep
fill 89 -12 -33 92 -11 -33 minecraft:dark_oak_leaves[persistent=true] keep
setblock 93 -12 -33 minecraft:dark_oak_leaves[persistent=true] keep
scoreboard players add #tm_slice dl_tmp 1
