# Chunk 2, -4 · 87/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 36 -16 -64 minecraft:dark_oak_log if block 47 -10 -49 minecraft:spruce_leaves if block 36 -7 -64 minecraft:dark_oak_leaves if block 38 -11 -62 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c087_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 36 -16 -64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 47 -10 -49 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 36 -7 -64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 38 -11 -62 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
