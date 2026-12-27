# Chunk 0, 0 · 3/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 0 -17 0 minecraft:polished_andesite if block 15 -17 15 minecraft:stone_bricks if block 0 -17 15 minecraft:polished_andesite if block 15 -17 0 minecraft:polished_andesite run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c003_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 0 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -17 15 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 0 -17 15 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
