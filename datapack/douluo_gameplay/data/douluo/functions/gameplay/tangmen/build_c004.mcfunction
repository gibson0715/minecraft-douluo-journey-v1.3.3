# Chunk -1, 0 · 4/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -16 -17 0 minecraft:polished_andesite if block -1 -17 15 minecraft:polished_andesite if block -16 -17 15 minecraft:stone_bricks if block -1 -17 0 minecraft:polished_andesite run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c004_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -16 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -1 -17 15 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -16 -17 15 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -1 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
