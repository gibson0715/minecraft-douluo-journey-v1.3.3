# Chunk 4, -3 · 101/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 78 -16 -39 minecraft:oak_log if block 78 -9 -39 minecraft:oak_leaves if block 76 -13 -41 minecraft:oak_leaves if block 76 -12 -37 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c101_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 78 -16 -39 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 78 -9 -39 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 76 -13 -41 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 76 -12 -37 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
