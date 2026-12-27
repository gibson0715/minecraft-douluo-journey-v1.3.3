# Chunk 0, 1 · 14/16. Check the live chunk before every slice.
function douluo:gameplay/storyline/scarlet/stream/open
execute unless score #sc_ready dl_tmp matches 1 run return 0
execute if score #sc_slice dl_tmp matches 0 if block 0 -21 16 minecraft:red_nether_bricks if block 15 -21 23 minecraft:polished_blackstone_bricks if block 0 -21 28 minecraft:polished_blackstone_bricks if block 6 -21 22 minecraft:polished_blackstone_bricks run scoreboard players set #sc_slice dl_tmp 1
execute if score #sc_slice dl_tmp matches 0 run function douluo:gameplay/storyline/scarlet/blocks/c014_0
execute unless score #sc_slice dl_tmp matches 1 run return 0
execute if block 0 -21 16 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block 15 -21 23 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block 0 -21 28 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if block 6 -21 22 minecraft:polished_blackstone run scoreboard players set #sc_slice dl_tmp 0
execute if score #sc_slice dl_tmp matches 0 run return 0
execute positioned 0.5 -4 18.5 unless entity @e[type=minecraft:text_display,tag=scarlet_altar_label,distance=..0.6] run summon minecraft:text_display 0.5 -4 18.5 {Tags:["scarlet_altar_label"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:128.0f,text:'{"text":"腥 红 祭 坛","color":"dark_red","bold":true,"extra":[{"text":"\\n蚀魂计划的核心 · 夜溟化身","color":"red","bold":false}]}'}
function douluo:gameplay/storyline/scarlet/stream/advance
