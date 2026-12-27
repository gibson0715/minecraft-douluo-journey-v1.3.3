# Chunk -4, 1 · 39/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -50 -16 22 minecraft:spruce_log if block -64 -12 30 minecraft:oak_leaves if block -50 -8 22 minecraft:spruce_leaves if block -57 -11 31 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c039_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -50 -16 22 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -64 -12 30 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -50 -8 22 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -57 -11 31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
