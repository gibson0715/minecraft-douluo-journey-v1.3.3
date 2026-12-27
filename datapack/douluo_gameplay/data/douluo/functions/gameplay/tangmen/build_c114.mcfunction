# Chunk 5, -3 · 114/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 81 -17 -33 minecraft:cobblestone if block 93 -12 -33 minecraft:dark_oak_leaves if block 80 -13 -41 minecraft:oak_leaves if block 80 -12 -37 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c114_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 81 -17 -33 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 93 -12 -33 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 -13 -41 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 80 -12 -37 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
