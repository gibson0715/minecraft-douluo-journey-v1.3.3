# Chunk 2, 1 · 29/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 32 -17 16 minecraft:stone_bricks if block 33 43 31 minecraft:polished_blackstone if block 33 11 31 minecraft:chiseled_polished_blackstone if block 32 -7 31 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c029_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 32 -17 16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 33 43 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 33 11 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 -7 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
