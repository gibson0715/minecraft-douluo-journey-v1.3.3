# Chunk 5, 4 · 115/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 80 -16 64 minecraft:polished_blackstone if block 81 43 79 minecraft:polished_blackstone if block 80 12 78 minecraft:red_nether_bricks if block 80 28 64 minecraft:polished_blackstone run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c115_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c115_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 80 -16 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 81 43 79 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 12 78 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 28 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
