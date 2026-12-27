# Chunk 3, -5 · 113/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 55 -16 -73 minecraft:birch_log if block 55 -8 -73 minecraft:birch_leaves if block 53 -12 -74 minecraft:birch_leaves if block 57 -12 -72 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c113_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 55 -16 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 55 -8 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 53 -12 -74 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 57 -12 -72 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
