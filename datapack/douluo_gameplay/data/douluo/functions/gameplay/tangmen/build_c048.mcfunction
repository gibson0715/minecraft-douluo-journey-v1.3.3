# Chunk 3, 1 · 48/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 51 -17 25 minecraft:cobblestone if block 63 -16 27 minecraft:mossy_cobblestone if block 55 -16 25 minecraft:mossy_cobblestone if block 53 -17 23 minecraft:mossy_cobblestone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c048_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 51 -17 25 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 63 -16 27 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 55 -16 25 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 53 -17 23 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
