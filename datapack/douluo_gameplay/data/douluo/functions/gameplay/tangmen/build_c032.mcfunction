# Chunk -2, -2 · 32/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -32 -17 -32 minecraft:stone_bricks if block -17 -8 -17 minecraft:dark_oak_planks if block -18 -11 -32 minecraft:stone_bricks if block -30 -17 -17 minecraft:stone_bricks run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c032_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -32 -17 -32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -8 -17 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -18 -11 -32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -30 -17 -17 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
