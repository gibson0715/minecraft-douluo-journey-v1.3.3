# Chunk 3, -2 · 63/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 53 -17 -22 minecraft:mossy_cobblestone if block 60 -9 -32 minecraft:dark_oak_leaves if block 63 -10 -19 minecraft:spruce_leaves if block 61 -16 -21 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c063_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 53 -17 -22 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 60 -9 -32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 63 -10 -19 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 61 -16 -21 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
