# Chunk -3, -1 · 30/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -34 -17 -16 minecraft:stone_bricks if block -47 -8 -15 minecraft:dark_oak_leaves if block -35 -13 -1 minecraft:mossy_stone_bricks if block -46 -16 -16 minecraft:dark_oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c030_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -34 -17 -16 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -47 -8 -15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -13 -1 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -46 -16 -16 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
