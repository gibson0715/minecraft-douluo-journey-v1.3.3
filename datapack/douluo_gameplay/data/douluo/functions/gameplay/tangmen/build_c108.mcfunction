# Chunk 5, 3 · 108/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 85 -17 49 minecraft:mossy_cobblestone if block 80 43 63 minecraft:polished_blackstone if block 80 15 48 minecraft:dark_oak_log if block 80 -1 63 minecraft:red_nether_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c108_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c108_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 85 -17 49 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 43 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 15 48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 -1 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
