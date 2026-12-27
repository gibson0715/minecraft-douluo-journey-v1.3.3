# Chunk -5, 4 · 95/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -70 -16 71 minecraft:birch_log if block -78 -10 64 minecraft:birch_leaves if block -70 -9 71 minecraft:birch_leaves if block -74 -11 64 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c095_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -70 -16 71 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -78 -10 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -70 -9 71 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -74 -11 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
