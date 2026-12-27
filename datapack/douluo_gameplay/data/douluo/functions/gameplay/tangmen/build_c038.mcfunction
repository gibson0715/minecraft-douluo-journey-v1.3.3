# Chunk -4, 0 · 38/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -63 -16 5 minecraft:dark_oak_log if block -50 -12 2 minecraft:birch_leaves if block -63 -8 5 minecraft:dark_oak_leaves if block -54 -13 5 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c038_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -63 -16 5 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -50 -12 2 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -63 -8 5 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -54 -13 5 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
