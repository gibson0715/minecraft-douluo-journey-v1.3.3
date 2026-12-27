# Chunk 0, 5 · 69/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 14 -16 84 minecraft:dark_oak_log if block 14 -7 84 minecraft:dark_oak_leaves if block 12 -11 83 minecraft:dark_oak_leaves if block 15 -11 86 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c069_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 14 -16 84 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 14 -7 84 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 12 -11 83 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -11 86 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
