# Chunk 2, 4 · 62/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 35 -17 72 minecraft:prismarine if block 32 43 64 minecraft:dark_oak_log if block 32 14 79 minecraft:chiseled_polished_blackstone if block 32 1 64 minecraft:dark_oak_log run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c062_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c062_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block 35 -17 72 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 43 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 14 79 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 1 64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 38.5 -14.55 74.5 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 38.5 -14.55 74.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2333}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.25f,1.25f,1.25f]},view_range:32.0f}
execute positioned 44.5 -14.55 68.5 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 44.5 -14.55 68.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2330}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.1f,1.1f,1.1f]},view_range:32.0f}
function douluo:gameplay/tangmen/stream/advance
