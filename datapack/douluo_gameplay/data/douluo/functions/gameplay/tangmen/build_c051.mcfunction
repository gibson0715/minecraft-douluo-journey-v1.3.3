# Chunk -2, -3 · 51/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -32 -17 -34 minecraft:stone_bricks if block -17 -8 -36 minecraft:dark_oak_slab if block -21 -17 -33 minecraft:stone_bricks if block -26 -12 -35 minecraft:stone_brick_wall run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c051_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -32 -17 -34 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -8 -36 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -21 -17 -33 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -26 -12 -35 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
