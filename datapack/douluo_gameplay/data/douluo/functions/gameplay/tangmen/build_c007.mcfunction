# Chunk 2, 3 · 7/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 46 -17 54 minecraft:blue_ice if block 32 43 63 minecraft:polished_blackstone if block 32 13 48 minecraft:dark_oak_log if block 32 -3 63 minecraft:stone_bricks run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c007_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 46 -17 54 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 43 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 13 48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 -3 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
