# Chunk 3, 2 · 56/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 51 -17 47 minecraft:packed_ice if block 63 43 32 minecraft:polished_blackstone if block 48 13 32 minecraft:dark_oak_log if block 63 -4 32 minecraft:stone_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c056_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c056_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 51 -17 47 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 63 43 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 48 13 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 63 -4 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
