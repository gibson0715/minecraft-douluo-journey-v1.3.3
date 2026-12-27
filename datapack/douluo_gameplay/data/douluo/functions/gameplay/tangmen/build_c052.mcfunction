# Chunk -2, 4 · 52/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -23 -16 74 minecraft:dark_oak_log if block -32 -9 64 minecraft:oak_leaves if block -23 -8 74 minecraft:dark_oak_leaves if block -25 -12 72 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c052_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -23 -16 74 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -32 -9 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -23 -8 74 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -25 -12 72 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
