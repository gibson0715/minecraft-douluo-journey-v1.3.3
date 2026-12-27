# Chunk -3, 5 · 86/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -45 -16 80 minecraft:birch_log if block -36 -9 90 minecraft:dark_oak_leaves if block -37 -16 89 minecraft:dark_oak_log if block -45 -9 80 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c086_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -45 -16 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -36 -9 90 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -37 -16 89 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -45 -9 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
