# Chunk 2, -1 · 36/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 32 -17 -16 minecraft:stone_bricks if block 46 -11 -7 minecraft:spruce_leaves if block 33 -17 -1 minecraft:polished_andesite if block 35 -12 -8 minecraft:stone_brick_wall run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c036_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 32 -17 -16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 46 -11 -7 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 33 -17 -1 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 35 -12 -8 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
