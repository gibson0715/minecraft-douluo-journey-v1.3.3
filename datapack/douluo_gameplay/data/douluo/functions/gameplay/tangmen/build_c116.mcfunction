# Chunk -5, -5 · 116/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -71 -17 -65 minecraft:polished_blackstone_bricks if block -65 43 -73 minecraft:chiseled_polished_blackstone if block -73 14 -65 minecraft:polished_blackstone_bricks if block -65 -1 -73 minecraft:polished_blackstone_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c116_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c116_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block -71 -17 -65 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -65 43 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -73 14 -65 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -65 -1 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
