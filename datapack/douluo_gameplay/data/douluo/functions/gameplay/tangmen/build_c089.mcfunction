# Chunk 4, -2 · 89/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 66 -16 -27 minecraft:spruce_log if block 77 -11 -31 minecraft:dark_oak_leaves if block 66 -8 -27 minecraft:spruce_leaves if block 75 -16 -29 minecraft:dark_oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c089_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 66 -16 -27 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 77 -11 -31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 66 -8 -27 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 75 -16 -29 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
