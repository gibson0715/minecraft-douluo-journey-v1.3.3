# Chunk 3, 3 · 8/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 56 -17 56 minecraft:sea_lantern if block 48 -17 62 minecraft:packed_ice if block 50 -17 48 minecraft:packed_ice if block 62 -17 48 minecraft:magma_block run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c008_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c008_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 56 -17 56 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 48 -17 62 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 50 -17 48 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 62 -17 48 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
