# Chunk 2, -5 · 106/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 32 -16 -73 minecraft:birch_log if block 37 -8 -65 minecraft:dark_oak_leaves if block 32 -8 -73 minecraft:birch_leaves if block 33 -12 -75 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c106_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 32 -16 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 37 -8 -65 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 -8 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 33 -12 -75 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
