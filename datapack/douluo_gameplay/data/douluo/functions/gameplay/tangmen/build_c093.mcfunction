# Chunk 5, 1 · 93/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 80 -16 31 minecraft:chiseled_polished_blackstone if block 81 43 31 minecraft:polished_blackstone if block 80 14 31 minecraft:chiseled_polished_blackstone if block 91 -12 16 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c093_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 80 -16 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 81 43 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 14 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 91 -12 16 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
