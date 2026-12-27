# Chunk 0, -4 · 68/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 0 -11 -63 minecraft:dark_oak_leaves if block 1 -10 -59 minecraft:dark_oak_leaves if block 0 -8 -62 minecraft:dark_oak_leaves if block 1 -11 -61 minecraft:dark_oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c068_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 0 -11 -63 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 1 -10 -59 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 0 -8 -62 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 1 -11 -61 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
function douluo:gameplay/tangmen/stream/advance
