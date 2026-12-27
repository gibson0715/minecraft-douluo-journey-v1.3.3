# Chunk 0, -2 · 26/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 0 -17 -32 minecraft:polished_andesite if block 15 -8 -17 minecraft:dark_oak_planks if block 0 -7 -20 minecraft:dark_oak_log if block 15 -17 -30 minecraft:polished_andesite run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c026_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 0 -17 -32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -8 -17 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 0 -7 -20 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -17 -30 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 0 -12.2 -17.2 unless entity @e[type=minecraft:text_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:text_display 0 -12.2 -17.2 {Tags:["dl_tm_decor"],text:'{"text":"唐  门","color":"gold","bold":true}',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}
execute positioned 3 -14.25 -31 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 3 -14.25 -31 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2301}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.2f,1.2f,1.2f]},view_range:32.0f}
function douluo:gameplay/tangmen/stream/advance
