# Chunk 1, -5 · 98/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 19 -16 -66 minecraft:oak_log if block 31 -9 -74 minecraft:birch_leaves if block 26 -8 -65 minecraft:spruce_leaves if block 27 -16 -66 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c098_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 19 -16 -66 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 -9 -74 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 26 -8 -65 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 27 -16 -66 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
