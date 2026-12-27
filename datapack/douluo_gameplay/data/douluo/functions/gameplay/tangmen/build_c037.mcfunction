# Chunk 2, 2 · 37/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 32 -17 32 minecraft:stone_bricks if block 47 43 32 minecraft:polished_blackstone if block 32 15 47 minecraft:mossy_stone_bricks if block 47 3 32 minecraft:mossy_stone_bricks run scoreboard players set #tm_slice dl_tmp 3
execute if score #tm_slice dl_tmp matches 2 run function douluo:gameplay/tangmen/blocks/c037_2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c037_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c037_0
execute unless score #tm_slice dl_tmp matches 3 run return 0
execute if block 32 -17 32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 47 43 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 32 15 47 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 47 3 32 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 38.5 -14.55 38.5 unless entity @e[type=minecraft:item_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:item_display 38.5 -14.55 38.5 {Tags:["dl_tm_decor"],item:{id:"minecraft:snowball",Count:1b,tag:{CustomModelData:2331}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.25f,1.25f,1.25f]},view_range:32.0f}
function douluo:gameplay/tangmen/stream/advance
