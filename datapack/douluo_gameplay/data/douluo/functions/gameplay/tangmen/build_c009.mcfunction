# Chunk 4, 3 · 9/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 64 -17 50 minecraft:magma_block if block 79 -10 60 minecraft:dark_oak_slab if block 78 -17 48 minecraft:dark_oak_planks if block 64 -17 62 minecraft:shroomlight run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c009_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 64 -17 50 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 -10 60 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 78 -17 48 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 64 -17 62 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
