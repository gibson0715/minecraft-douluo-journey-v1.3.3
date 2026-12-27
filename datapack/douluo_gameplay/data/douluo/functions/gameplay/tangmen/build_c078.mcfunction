# Chunk 4, -1 · 78/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 64 -16 -8 minecraft:oak_log if block 77 -13 -15 minecraft:dark_oak_leaves if block 64 -9 -8 minecraft:oak_leaves if block 74 -10 -12 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c078_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 64 -16 -8 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 77 -13 -15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 64 -9 -8 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 74 -10 -12 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
