# Chunk -1, -5 · 90/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -6 -16 -71 minecraft:spruce_log if block -6 -8 -71 minecraft:spruce_leaves if block -8 -12 -73 minecraft:spruce_leaves if block -5 -12 -69 minecraft:spruce_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c090_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -6 -16 -71 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -6 -8 -71 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -8 -12 -73 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -5 -12 -69 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
