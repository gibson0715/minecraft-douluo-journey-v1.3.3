# Chunk -3, 2 · 31/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -34 -17 32 minecraft:stone_bricks if block -35 -12 47 minecraft:dark_oak_leaves if block -35 -12 35 minecraft:stone_brick_wall if block -33 -15 35 minecraft:mossy_stone_bricks run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c031_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -34 -17 32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -12 47 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -12 35 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -33 -15 35 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
