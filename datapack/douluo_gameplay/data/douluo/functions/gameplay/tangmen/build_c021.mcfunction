# Chunk 1, 2 · 21/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 16 -17 32 minecraft:stone_bricks if block 31 43 33 minecraft:polished_blackstone if block 31 11 33 minecraft:chiseled_polished_blackstone if block 31 -7 32 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c021_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 16 -17 32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 43 33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 11 33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 -7 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
