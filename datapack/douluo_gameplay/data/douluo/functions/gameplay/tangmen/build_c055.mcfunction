# Chunk 3, -1 · 55/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 62 -13 -9 minecraft:oak_leaves if block 63 -12 -6 minecraft:oak_leaves if block 63 -10 -8 minecraft:oak_leaves if block 62 -13 -7 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c055_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 62 -13 -9 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 63 -12 -6 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 63 -10 -8 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 62 -13 -7 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
