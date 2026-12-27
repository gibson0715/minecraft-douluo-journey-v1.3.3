# Chunk 4, 4 · 102/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 70 -17 70 minecraft:honey_block if block 79 43 79 minecraft:polished_blackstone if block 79 12 79 minecraft:chiseled_polished_blackstone if block 79 -5 79 minecraft:chiseled_polished_blackstone run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c102_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 70 -17 70 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 43 79 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 12 79 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 79 -5 79 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 74.5 -14.55 74.5 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 74.5 -14.55 74.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2334}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.25f,1.25f,1.25f]},view_range:32.0f}
function douluo:gameplay/tangmen/stream/advance
