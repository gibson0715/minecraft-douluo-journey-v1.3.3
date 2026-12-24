execute in minecraft:overworld positioned 3584 72 1035 as @e[type=minecraft:marker,tag=dl_story_yan,sort=nearest,limit=1] run tag @s add dl_keep_v16_yan
execute in minecraft:overworld run kill @e[type=minecraft:marker,tag=dl_story_yan,tag=!dl_keep_v16_yan]
execute in minecraft:overworld run tag @e[type=minecraft:marker,tag=dl_keep_v16_yan,tag=dl_story_yan] remove dl_keep_v16_yan
execute in minecraft:overworld positioned 3584 72 1035 as @e[type=minecraft:item_display,tag=dl_story_model_yan,sort=nearest,limit=1] run tag @s add dl_keep_v16_yan
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_story_model_yan,tag=!dl_keep_v16_yan]
execute in minecraft:overworld run tag @e[type=minecraft:item_display,tag=dl_keep_v16_yan,tag=dl_story_model_yan] remove dl_keep_v16_yan
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_yan,limit=1] item.tag.CustomModelData set value 7014
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_yan,limit=1] transformation.scale set value [0.98f,0.98f,0.98f]
execute in minecraft:overworld positioned 3584 72 1035 as @e[type=minecraft:text_display,tag=dl_story_name_yan,sort=nearest,limit=1] run tag @s add dl_keep_v16_yan
execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=dl_story_name_yan,tag=!dl_keep_v16_yan]
execute in minecraft:overworld run tag @e[type=minecraft:text_display,tag=dl_keep_v16_yan,tag=dl_story_name_yan] remove dl_keep_v16_yan
execute in minecraft:overworld positioned 3584 72 1035 unless entity @e[type=minecraft:marker,tag=dl_story_yan,tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {Tags:["dl_story_npc","dl_story_yan","dl_v15"]}
execute in minecraft:overworld positioned 3584 72 1035 unless entity @e[type=minecraft:item_display,tag=dl_story_model_yan,tag=dl_v15,distance=..24] run summon minecraft:item_display 3584 72.49 1035 {Tags:["dl_story_model","dl_story_model_yan","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7014}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[0.98f,0.98f,0.98f]},view_range:32.0f}
execute in minecraft:overworld positioned 3584 72 1035 unless entity @e[type=minecraft:text_display,tag=dl_story_name_yan,tag=dl_v15,distance=..24] run summon minecraft:text_display 3584 74.19 1035 {Tags:["dl_story_name","dl_story_name_yan","dl_v15"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:32.0f,text:'{"text":"焱","color":"gold","bold":true,"extra":[{"text":"\\n武魂殿黄金一代·火焰领主","color":"gray","bold":false}]}'}
