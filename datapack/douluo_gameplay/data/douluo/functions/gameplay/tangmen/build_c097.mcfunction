# Chunk -2, -5 · 97/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -32 -17 -71 minecraft:mossy_cobblestone if block -18 -11 -65 minecraft:dark_oak_leaves if block -29 -9 -76 minecraft:spruce_leaves if block -29 -15 -76 minecraft:spruce_log run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c097_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -32 -17 -71 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -18 -11 -65 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -29 -9 -76 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -29 -15 -76 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
