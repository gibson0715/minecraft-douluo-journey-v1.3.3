# Chunk 2, 5 · 88/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 32 -16 80 minecraft:polished_blackstone_bricks if block 47 43 80 minecraft:polished_blackstone if block 33 15 81 minecraft:chiseled_polished_blackstone if block 47 -1 80 minecraft:stone_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c088_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c088_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 32 -16 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 47 43 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 33 15 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 47 -1 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
