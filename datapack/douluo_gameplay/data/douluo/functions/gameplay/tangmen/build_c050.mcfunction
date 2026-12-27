# Chunk -4, 2 · 50/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -54 -17 47 minecraft:mossy_cobblestone if block -60 -8 32 minecraft:dark_oak_leaves if block -52 -7 45 minecraft:oak_leaves if block -59 -16 33 minecraft:dark_oak_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c050_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -54 -17 47 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -60 -8 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -52 -7 45 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -59 -16 33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
