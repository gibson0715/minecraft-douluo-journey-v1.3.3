# Chunk -1, 4 · 43/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -12 -16 73 minecraft:spruce_log if block -10 -9 66 minecraft:oak_leaves if block -12 -9 73 minecraft:spruce_leaves if block -11 -15 67 minecraft:oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c043_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -12 -16 73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -10 -9 66 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -12 -9 73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -11 -15 67 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
