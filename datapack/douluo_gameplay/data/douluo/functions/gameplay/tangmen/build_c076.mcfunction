# Chunk 1, -4 · 76/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 20 -17 -60 minecraft:mossy_cobblestone if block 29 -11 -64 minecraft:spruce_leaves if block 18 -12 -64 minecraft:oak_leaves if block 25 -10 -64 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c076_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 20 -17 -60 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 29 -11 -64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 18 -12 -64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 25 -10 -64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
