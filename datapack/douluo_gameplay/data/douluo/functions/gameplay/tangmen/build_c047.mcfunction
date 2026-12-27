# Chunk 3, 0 · 47/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 51 -16 2 minecraft:birch_log if block 62 -12 15 minecraft:spruce_leaves if block 51 -8 2 minecraft:birch_leaves if block 58 -13 11 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c047_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 51 -16 2 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 62 -12 15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 51 -8 2 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 58 -13 11 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
