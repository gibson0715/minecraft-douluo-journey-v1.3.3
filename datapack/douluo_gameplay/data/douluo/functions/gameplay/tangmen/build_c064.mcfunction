# Chunk -5, 0 · 64/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -75 -16 2 minecraft:oak_log if block -65 -11 6 minecraft:dark_oak_leaves if block -74 -12 11 minecraft:oak_leaves if block -75 -7 2 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c064_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -75 -16 2 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -65 -11 6 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -74 -12 11 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -75 -7 2 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
