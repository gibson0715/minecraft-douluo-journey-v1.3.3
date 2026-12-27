# Chunk -4, 5 · 96/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -59 -16 86 minecraft:dark_oak_log if block -52 -7 88 minecraft:spruce_leaves if block -59 -8 86 minecraft:dark_oak_leaves if block -52 -15 88 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c096_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -59 -16 86 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -52 -7 88 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -59 -8 86 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -52 -15 88 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
