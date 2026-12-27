# Chunk -2, 5 · 75/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -21 -16 85 minecraft:spruce_log if block -17 -11 94 minecraft:oak_leaves if block -21 -7 85 minecraft:spruce_leaves if block -19 -11 83 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c075_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -21 -16 85 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -17 -11 94 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -21 -7 85 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -19 -11 83 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
