# Chunk 4, -5 · 117/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 67 -17 -73 minecraft:cobblestone if block 79 -8 -78 minecraft:dark_oak_leaves if block 67 -7 -72 minecraft:spruce_leaves if block 67 -12 -72 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c117_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 67 -17 -73 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 -8 -78 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 67 -7 -72 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 67 -12 -72 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
