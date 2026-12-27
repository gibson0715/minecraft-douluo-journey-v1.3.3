# Chunk -5, 2 · 73/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -75 -16 32 minecraft:birch_log if block -74 -8 41 minecraft:spruce_leaves if block -75 -7 32 minecraft:birch_leaves if block -74 -16 40 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c073_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -75 -16 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -74 -8 41 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -75 -7 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -74 -16 40 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
