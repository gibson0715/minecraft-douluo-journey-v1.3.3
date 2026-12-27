# Chunk -4, -4 · 6/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -56 -17 -56 minecraft:polished_blackstone_bricks if block -64 -17 -64 minecraft:polished_blackstone if block -49 -17 -64 minecraft:polished_blackstone if block -64 -17 -49 minecraft:polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c006_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block -56 -17 -56 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -64 -17 -64 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -49 -17 -64 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -64 -17 -49 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
