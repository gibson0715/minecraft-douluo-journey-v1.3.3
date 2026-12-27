# Chunk -5, 3 · 85/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -76 -16 63 minecraft:birch_log if block -70 -10 49 minecraft:dark_oak_leaves if block -76 -7 63 minecraft:birch_leaves if block -72 -16 51 minecraft:dark_oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c085_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -76 -16 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -70 -10 49 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -76 -7 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -72 -16 51 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
