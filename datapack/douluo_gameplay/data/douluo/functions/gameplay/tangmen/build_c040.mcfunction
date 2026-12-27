# Chunk -3, -2 · 40/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -40 -17 -32 minecraft:cobblestone if block -46 -8 -17 minecraft:dark_oak_leaves if block -33 -17 -17 minecraft:stone_bricks if block -35 -8 -27 minecraft:sea_lantern run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c040_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -40 -17 -32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -46 -8 -17 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -33 -17 -17 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -35 -8 -27 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
