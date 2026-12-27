# Chunk -3, -4 · 5/119. Check the live chunk before every slice.
function douluo:gameplay/tangmen/stream/open
execute unless score #tm_ready dl_tmp matches 1 run return 0
execute if score #tm_slice dl_tmp matches 0 if block -48 -17 -64 minecraft:polished_blackstone if block -38 43 -49 minecraft:polished_blackstone if block -38 10 -49 minecraft:polished_blackstone if block -39 26 -64 minecraft:polished_blackstone_bricks run scoreboard players set #tm_slice dl_tmp 2
execute if score #tm_slice dl_tmp matches 1 run function douluo:gameplay/tangmen/blocks/c005_1
execute if score #tm_slice dl_tmp matches 0 run function douluo:gameplay/tangmen/blocks/c005_0
execute unless score #tm_slice dl_tmp matches 2 run return 0
execute if block -48 -17 -64 minecraft:grass_block run scoreboard players set #tm_slice dl_tmp 0
execute if block -38 43 -49 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -38 10 -49 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if block -39 26 -64 minecraft:air run scoreboard players set #tm_slice dl_tmp 0
execute if score #tm_slice dl_tmp matches 0 run return 0
execute positioned -35.3 -11.4 -56 unless entity @e[type=minecraft:text_display,tag=dl_tm_decor,distance=..0.6] run summon minecraft:text_display -35.3 -11.4 -56 {Tags:["dl_tm_decor"],text:'{"text":"唐 门 试 炼 场","color":"gold","bold":true}',billboard:"center",alignment:"center",background:0,shadow:1b,see_through:0b,view_range:64.0f}
function douluo:gameplay/tangmen/stream/advance
