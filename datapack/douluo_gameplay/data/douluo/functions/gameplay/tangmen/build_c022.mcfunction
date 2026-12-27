# Chunk -3, 0 · 22/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -34 -17 0 minecraft:polished_andesite if block -35 -13 15 minecraft:mossy_stone_bricks if block -33 -17 8 minecraft:stone_bricks if block -35 -13 4 minecraft:cracked_stone_bricks run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c022_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -34 -17 0 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -13 15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -33 -17 8 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -13 4 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
