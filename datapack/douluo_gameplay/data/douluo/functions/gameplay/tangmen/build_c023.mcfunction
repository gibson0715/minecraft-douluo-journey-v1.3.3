# Chunk -3, 1 · 23/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -34 -17 16 minecraft:stone_bricks if block -48 -11 24 minecraft:spruce_leaves if block -35 -15 31 minecraft:mossy_stone_bricks if block -35 -13 23 minecraft:stone_bricks run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c023_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -34 -17 16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -48 -11 24 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -15 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -13 23 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
