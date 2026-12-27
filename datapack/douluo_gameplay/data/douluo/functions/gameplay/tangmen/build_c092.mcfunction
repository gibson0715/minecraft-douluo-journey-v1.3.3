# Chunk 5, 0 · 92/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 84 -17 3 minecraft:mossy_cobblestone if block 89 -9 15 minecraft:dark_oak_leaves if block 90 -8 4 minecraft:dark_oak_leaves if block 80 -13 14 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c092_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 84 -17 3 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 89 -9 15 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 90 -8 4 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 -13 14 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
