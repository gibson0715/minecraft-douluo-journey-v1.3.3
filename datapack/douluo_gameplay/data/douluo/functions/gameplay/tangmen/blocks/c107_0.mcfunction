# Chunk 5, -2 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill 80 -17 -32 81 -17 -32 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 82 -17 -32 83 -17 -32 minecraft:stone replace minecraft:grass_block
fill 84 -17 -32 84 -17 -32 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 81 -17 -31 81 -17 -31 minecraft:mossy_cobblestone replace minecraft:grass_block
fill 82 -17 -31 82 -17 -31 minecraft:cobblestone replace minecraft:grass_block
fill 83 -17 -31 83 -17 -31 minecraft:stone replace minecraft:grass_block
fill 82 -17 -30 82 -17 -30 minecraft:stone replace minecraft:grass_block
fill 81 -16 -32 81 -16 -31 minecraft:mossy_cobblestone keep
setblock 83 -16 -31 minecraft:cobblestone keep
fill 91 -16 -31 91 -13 -31 minecraft:dark_oak_log keep
setblock 82 -15 -31 minecraft:mossy_cobblestone keep
fill 89 -12 -32 93 -11 -30 minecraft:dark_oak_leaves[persistent=true] keep
fill 90 -12 -29 92 -11 -29 minecraft:dark_oak_leaves[persistent=true] keep
setblock 93 -11 -29 minecraft:dark_oak_leaves[persistent=true] keep
fill 91 -10 -32 91 -9 -30 minecraft:dark_oak_leaves[persistent=true] keep
fill 90 -10 -31 90 -9 -30 minecraft:dark_oak_leaves[persistent=true] keep
fill 92 -10 -31 92 -9 -31 minecraft:dark_oak_leaves[persistent=true] keep
setblock 90 -9 -32 minecraft:dark_oak_leaves[persistent=true] keep
setblock 92 -9 -32 minecraft:dark_oak_leaves[persistent=true] keep
setblock 92 -9 -30 minecraft:dark_oak_leaves[persistent=true] keep
setblock 91 -8 -31 minecraft:dark_oak_leaves[persistent=true] keep
scoreboard players add #tm_slice dl_tmp 1
