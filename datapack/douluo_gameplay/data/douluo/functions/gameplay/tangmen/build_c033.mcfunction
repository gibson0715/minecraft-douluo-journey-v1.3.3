# Chunk -2, 3 · 33/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -22 -16 61 minecraft:spruce_log if block -32 -10 48 minecraft:dark_oak_leaves if block -17 -10 50 minecraft:spruce_leaves if block -32 -11 63 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c033_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -22 -16 61 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -32 -10 48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -10 50 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -32 -11 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
