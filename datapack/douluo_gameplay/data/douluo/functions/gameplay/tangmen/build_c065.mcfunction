# Chunk -5, 1 · 65/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -74 -16 25 minecraft:dark_oak_log if block -65 -10 28 minecraft:oak_leaves if block -75 -8 31 minecraft:birch_leaves if block -73 -8 24 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c065_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -74 -16 25 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -65 -10 28 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -75 -8 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -73 -8 24 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
