# Chunk -4, -1 · 49/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -52 -16 -6 minecraft:birch_log if block -64 -8 -15 minecraft:birch_leaves if block -52 -7 -6 minecraft:birch_leaves if block -50 -11 -8 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c049_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -52 -16 -6 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -64 -8 -15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -52 -7 -6 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -50 -11 -8 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
