# Chunk 1, 1 · 17/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 16 -17 16 minecraft:stone_bricks if block 31 43 31 minecraft:polished_blackstone if block 31 9 31 minecraft:chiseled_polished_blackstone if block 31 -13 31 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c017_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 16 -17 16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 43 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 9 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 31 -13 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
