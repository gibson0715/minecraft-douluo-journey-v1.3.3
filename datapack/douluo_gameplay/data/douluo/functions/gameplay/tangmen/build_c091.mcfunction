# Chunk 0, -5 · 91/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 4 -16 -69 minecraft:birch_log if block 10 -12 -78 minecraft:dark_oak_leaves if block 4 -7 -69 minecraft:birch_leaves if block 6 -13 -75 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c091_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 4 -16 -69 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 10 -12 -78 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 4 -7 -69 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 6 -13 -75 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
