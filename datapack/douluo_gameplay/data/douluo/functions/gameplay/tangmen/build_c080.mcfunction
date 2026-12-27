# Chunk -4, -3 · 80/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -64 -17 -48 minecraft:polished_blackstone_bricks if block -49 43 -38 minecraft:polished_blackstone if block -49 10 -38 minecraft:polished_blackstone if block -64 26 -39 minecraft:polished_blackstone_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c080_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c080_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block -64 -17 -48 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -49 43 -38 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -49 10 -38 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -64 26 -39 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
