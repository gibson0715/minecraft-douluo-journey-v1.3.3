# Chunk 3, -4 · 99/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 57 -17 -58 minecraft:mossy_cobblestone if block 48 -9 -49 minecraft:spruce_leaves if block 61 -15 -58 minecraft:mossy_cobblestone if block 50 -12 -50 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c099_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 57 -17 -58 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 48 -9 -49 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 61 -15 -58 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 50 -12 -50 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
