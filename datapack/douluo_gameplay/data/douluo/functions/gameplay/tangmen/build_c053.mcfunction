# Chunk 1, -3 · 53/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 16 -17 -34 minecraft:polished_andesite if block 31 -13 -35 minecraft:stone_bricks if block 16 -13 -47 minecraft:dark_oak_leaves if block 20 -8 -36 minecraft:dark_oak_slab run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c053_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 16 -17 -34 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 -13 -35 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 16 -13 -47 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 20 -8 -36 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
