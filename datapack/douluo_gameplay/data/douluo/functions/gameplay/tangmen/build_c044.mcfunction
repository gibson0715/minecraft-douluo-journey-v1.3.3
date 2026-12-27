# Chunk 0, -3 · 44/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 0 -17 -34 minecraft:polished_andesite if block 15 -12 -47 minecraft:dark_oak_leaves if block 15 -17 -33 minecraft:polished_andesite if block 8 -8 -36 minecraft:dark_oak_slab run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c044_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 0 -17 -34 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -12 -47 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -17 -33 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 8 -8 -36 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
