# Chunk 4, 2 · 79/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 70 -17 35 minecraft:blackstone if block 79 43 32 minecraft:polished_blackstone if block 64 15 32 minecraft:dark_oak_log if block 79 1 32 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c079_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c079_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 70 -17 35 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 43 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 64 15 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 1 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 74.5 -14.55 38.5 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 74.5 -14.55 38.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2332}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.25f,1.25f,1.25f]},view_range:32.0f}
execute positioned 68.5 -14.55 45.5 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 68.5 -14.55 45.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2220}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.25f,1.25f,1.25f]},view_range:32.0f}
function douluo:gameplay/tangmen/stream/advance
