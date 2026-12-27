# Chunk -3, 2 · 1/1. Filtered floor, keep above. Called only after stream/open.
fill -34 -17 32 -34 -17 34 minecraft:stone_bricks replace minecraft:grass_block
fill -33 -17 32 -33 -17 32 minecraft:stone_bricks replace minecraft:grass_block
fill -33 -17 33 -33 -17 33 minecraft:andesite replace minecraft:grass_block
fill -33 -17 34 -33 -17 34 minecraft:stone_bricks replace minecraft:grass_block
fill -35 -16 32 -35 -14 32 minecraft:mossy_stone_bricks keep
fill -35 -16 33 -35 -16 34 minecraft:cracked_stone_bricks keep
fill -35 -16 35 -35 -14 35 minecraft:stone_bricks keep
setblock -34 -16 35 minecraft:mossy_stone_bricks keep
setblock -33 -16 35 minecraft:stone_bricks keep
fill -35 -15 33 -35 -14 33 minecraft:stone_bricks keep
fill -35 -15 34 -35 -14 34 minecraft:mossy_stone_bricks keep
setblock -34 -15 35 minecraft:stone_bricks keep
setblock -33 -15 35 minecraft:mossy_stone_bricks keep
setblock -34 -14 35 minecraft:mossy_stone_bricks keep
setblock -33 -14 35 minecraft:stone_bricks keep
setblock -35 -13 32 minecraft:stone_bricks keep
setblock -35 -13 33 minecraft:mossy_stone_bricks keep
setblock -35 -13 34 minecraft:stone_bricks keep
setblock -35 -13 35 minecraft:mossy_stone_bricks keep
setblock -34 -13 35 minecraft:stone_bricks keep
setblock -33 -13 35 minecraft:cracked_stone_bricks keep
fill -34 -13 47 -33 -12 47 minecraft:dark_oak_leaves[persistent=true] keep
fill -35 -12 34 -35 -12 35 minecraft:stone_brick_wall keep
setblock -35 -12 47 minecraft:dark_oak_leaves[persistent=true] keep
scoreboard players add #tm_slice dl_tmp 1
