# Chunk -3, -3 · 59/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -48 -17 -48 minecraft:polished_blackstone if block -47 43 -39 minecraft:chiseled_polished_blackstone if block -39 14 -48 minecraft:polished_blackstone if block -35 -8 -33 minecraft:sea_lantern run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c059_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c059_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block -48 -17 -48 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -47 43 -39 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -39 14 -48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -8 -33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
