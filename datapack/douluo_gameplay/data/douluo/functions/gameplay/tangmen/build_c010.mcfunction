# Chunk -2, 0 · 10/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -32 -17 0 minecraft:polished_andesite if block -17 -17 15 minecraft:stone_bricks if block -32 -17 15 minecraft:stone_bricks if block -17 -17 0 minecraft:polished_andesite run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c010_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -32 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -17 15 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -32 -17 15 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
