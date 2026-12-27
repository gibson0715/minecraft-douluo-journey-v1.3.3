# Chunk 0, 2 · 15/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block 0 -17 32 minecraft:polished_andesite if block 11 -8 47 minecraft:spruce_leaves if block 15 -17 34 minecraft:stone_bricks if block 7 -8 35 minecraft:dark_oak_slab run scoreboard players set #tm_slice dl_tmp 1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c015_0
execute unless score #tm_slice dl_tmp matches 1 run return 0
execute if block 0 -17 32 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 11 -8 47 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block 15 -17 34 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block 7 -8 35 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned 0 -8.6 35.8 unless entity @e[type=minecraft:text_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:text_display 0 -8.6 35.8 {Tags:["dl_tm_decor"],text:'{"text":"唐 门 遗 址","color":"yellow","bold":true}',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}
function douluo:gameplay/tangmen/stream/advance
