# Chunk -2, -1 · 18/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -32 -17 -16 minecraft:stone_bricks if block -17 -17 -1 minecraft:polished_andesite if block -17 -8 -16 minecraft:dark_oak_slab if block -32 -17 -1 minecraft:polished_andesite run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c018_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -32 -17 -16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -17 -1 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -8 -16 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -32 -17 -1 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
