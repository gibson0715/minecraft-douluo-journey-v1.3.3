# Chunk -4, 3 · 58/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -55 -17 48 minecraft:mossy_cobblestone if block -56 -10 63 minecraft:spruce_leaves if block -51 -16 48 minecraft:cobblestone if block -54 -13 62 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c058_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -55 -17 48 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -56 -10 63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -51 -16 48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -54 -13 62 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
