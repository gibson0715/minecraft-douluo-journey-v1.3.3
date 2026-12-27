# Chunk -2, -4 · 74/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -27 -17 -58 minecraft:stone if block -17 -12 -49 minecraft:birch_leaves if block -31 -9 -55 minecraft:oak_leaves if block -31 -15 -55 minecraft:oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c074_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -27 -17 -58 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -12 -49 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -31 -9 -55 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -31 -15 -55 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
