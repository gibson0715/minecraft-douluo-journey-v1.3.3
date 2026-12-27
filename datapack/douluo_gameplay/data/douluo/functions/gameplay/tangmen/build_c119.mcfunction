# Chunk 5, -5 · 119/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 80 -16 -77 minecraft:dark_oak_log if block 80 -7 -77 minecraft:dark_oak_leaves if block 82 -11 -75 minecraft:dark_oak_leaves if block 80 -11 -79 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c119_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 80 -16 -77 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 -7 -77 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 82 -11 -75 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 -11 -79 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
