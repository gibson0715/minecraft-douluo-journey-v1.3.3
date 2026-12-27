# Chunk 1, 3 · 35/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 19 -16 50 minecraft:oak_log if block 19 -9 50 minecraft:oak_leaves if block 17 -13 52 minecraft:oak_leaves if block 17 -12 48 minecraft:oak_leaves run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c035_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 19 -16 50 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 19 -9 50 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 17 -13 52 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 17 -12 48 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 31.4 -7.0 56 unless entity @e[type=minecraft:text_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:text_display 31.4 -7.0 56 {Tags:["dl_tm_decor"],text:'{"text":"冰 火 两 仪 眼","color":"aqua","bold":true}',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}
function douluo:gameplay/tangmen/stream/advance
