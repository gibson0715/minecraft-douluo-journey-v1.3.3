# Chunk 0, 1 · 1/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 0 -17 24 minecraft:polished_andesite if block 15 -17 16 minecraft:stone_bricks if block 14 -17 31 minecraft:stone_bricks if block 5 -17 16 minecraft:stone_bricks run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c001_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 0 -17 24 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -17 16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 14 -17 31 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 5 -17 16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
