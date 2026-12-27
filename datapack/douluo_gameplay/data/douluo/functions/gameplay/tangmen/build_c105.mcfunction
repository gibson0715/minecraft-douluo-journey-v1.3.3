# Chunk -3, -5 · 105/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -48 -17 -72 minecraft:polished_blackstone_bricks if block -39 43 -65 minecraft:chiseled_polished_blackstone if block -47 14 -73 minecraft:polished_blackstone_bricks if block -39 -2 -65 minecraft:polished_blackstone_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c105_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c105_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block -48 -17 -72 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -39 43 -65 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -47 14 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -39 -2 -65 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
