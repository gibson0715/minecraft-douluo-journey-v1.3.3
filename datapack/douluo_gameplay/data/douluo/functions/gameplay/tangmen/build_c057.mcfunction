# Chunk -4, -2 · 57/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -64 -11 -17 minecraft:birch_leaves if block -64 -10 -17 minecraft:birch_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c057_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -64 -11 -17 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -64 -10 -17 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
