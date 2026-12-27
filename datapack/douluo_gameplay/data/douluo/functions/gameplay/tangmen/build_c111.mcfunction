# Chunk 4, 5 · 111/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 64 -16 80 minecraft:polished_blackstone if block 79 43 81 minecraft:polished_blackstone if block 78 12 80 minecraft:red_nether_bricks if block 64 28 80 minecraft:polished_blackstone run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c111_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c111_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 64 -16 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 43 81 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 78 12 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 64 28 80 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
