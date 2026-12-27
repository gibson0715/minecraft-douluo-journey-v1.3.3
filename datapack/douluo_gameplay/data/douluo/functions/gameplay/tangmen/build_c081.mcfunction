# Chunk -4, 4 · 81/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -56 -16 64 minecraft:spruce_log if block -50 -10 74 minecraft:spruce_leaves if block -56 -9 64 minecraft:spruce_leaves if block -52 -16 72 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c081_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -56 -16 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -50 -10 74 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -56 -9 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -52 -16 72 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
