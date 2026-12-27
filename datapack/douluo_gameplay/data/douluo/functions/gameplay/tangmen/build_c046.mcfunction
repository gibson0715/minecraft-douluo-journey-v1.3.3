# Chunk 2, -2 · 46/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 32 -17 -32 minecraft:stone_bricks if block 35 -12 -17 minecraft:mossy_stone_brick_wall if block 32 -17 -23 minecraft:cracked_stone_bricks if block 35 -12 -26 minecraft:stone_brick_wall run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c046_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 32 -17 -32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 35 -12 -17 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 -17 -23 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 35 -12 -26 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
