# Chunk 5, 5 · 118/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 80 -16 80 minecraft:polished_blackstone_bricks if block 81 43 81 minecraft:polished_blackstone if block 80 14 80 minecraft:polished_blackstone_bricks if block 81 -1 81 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c118_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 80 -16 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 81 43 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 14 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 81 -1 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
