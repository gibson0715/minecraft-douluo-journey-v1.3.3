# Chunk -5, -1 · 72/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -69 -17 -6 minecraft:mossy_cobblestone if block -65 -8 -16 minecraft:birch_leaves if block -75 -10 -3 minecraft:birch_leaves if block -65 -16 -15 minecraft:birch_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c072_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -69 -17 -6 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -65 -8 -16 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -75 -10 -3 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -65 -16 -15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
