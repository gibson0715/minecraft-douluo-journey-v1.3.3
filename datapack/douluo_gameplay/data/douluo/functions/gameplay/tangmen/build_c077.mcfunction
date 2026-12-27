# Chunk 1, 5 · 77/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 23 -17 80 minecraft:cobblestone if block 31 43 81 minecraft:polished_blackstone if block 31 12 81 minecraft:chiseled_polished_blackstone if block 31 -4 81 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c077_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 23 -17 80 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 43 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 12 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 -4 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
