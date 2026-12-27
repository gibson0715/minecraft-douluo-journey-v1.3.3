# Chunk 4, -4 · 110/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 69 -16 -58 minecraft:dark_oak_log if block 69 -7 -58 minecraft:dark_oak_leaves if block 71 -11 -60 minecraft:dark_oak_leaves if block 67 -11 -57 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c110_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 69 -16 -58 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 69 -7 -58 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 71 -11 -60 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 67 -11 -57 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
