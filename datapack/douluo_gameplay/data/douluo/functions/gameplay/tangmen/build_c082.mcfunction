# Chunk 3, -3 · 82/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 48 -16 -48 minecraft:spruce_log if block 61 -11 -33 minecraft:dark_oak_leaves if block 48 -8 -48 minecraft:spruce_leaves if block 59 -16 -33 minecraft:dark_oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c082_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 48 -16 -48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 61 -11 -33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 48 -8 -48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 59 -16 -33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
