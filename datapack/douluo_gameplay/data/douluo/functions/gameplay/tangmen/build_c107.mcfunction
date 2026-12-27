# Chunk 5, -2 · 107/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 80 -17 -32 minecraft:mossy_cobblestone if block 93 -11 -29 minecraft:dark_oak_leaves if block 91 -16 -31 minecraft:dark_oak_log if block 89 -11 -32 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c107_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 80 -17 -32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 93 -11 -29 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 91 -16 -31 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 89 -11 -32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
