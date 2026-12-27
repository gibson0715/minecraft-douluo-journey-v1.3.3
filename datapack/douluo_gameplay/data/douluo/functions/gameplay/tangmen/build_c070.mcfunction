# Chunk 4, 0 · 70/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 69 -16 6 minecraft:spruce_log if block 79 -12 15 minecraft:oak_leaves if block 79 -10 3 minecraft:spruce_leaves if block 69 -7 6 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c070_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 69 -16 6 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 -12 15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 -10 3 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 69 -7 6 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
