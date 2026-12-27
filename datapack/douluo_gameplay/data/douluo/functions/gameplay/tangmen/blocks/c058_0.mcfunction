# Chunk -4, 3 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill -55 -17 48 -54 -17 48 minecraft:mossy_cobblestone replace minecraft:grass_block
fill -53 -17 48 -53 -17 49 minecraft:stone replace minecraft:grass_block
fill -52 -17 48 -51 -17 48 minecraft:cobblestone replace minecraft:grass_block
fill -54 -17 49 -54 -17 49 minecraft:cobblestone replace minecraft:grass_block
fill -52 -17 49 -52 -17 49 minecraft:stone replace minecraft:grass_block
fill -53 -17 50 -53 -17 50 minecraft:mossy_cobblestone replace minecraft:grass_block
fill -55 -16 48 -54 -16 48 minecraft:cobblestone keep
fill -53 -16 48 -53 -16 49 minecraft:mossy_cobblestone keep
setblock -51 -16 48 minecraft:cobblestone keep
setblock -52 -16 49 minecraft:cobblestone keep
setblock -54 -15 48 minecraft:mossy_cobblestone keep
setblock -52 -15 48 minecraft:mossy_cobblestone keep
setblock -53 -15 49 minecraft:mossy_cobblestone keep
fill -57 -13 62 -55 -12 63 minecraft:spruce_leaves[persistent=true] keep
fill -54 -13 62 -54 -13 63 minecraft:spruce_leaves[persistent=true] keep
fill -58 -13 63 -58 -12 63 minecraft:spruce_leaves[persistent=true] keep
setblock -54 -12 63 minecraft:spruce_leaves[persistent=true] keep
fill -57 -11 63 -56 -11 63 minecraft:spruce_leaves[persistent=true] keep
fill -56 -10 63 -55 -10 63 minecraft:spruce_leaves[persistent=true] keep
scoreboard players add #tm_slice dl_tmp 1
