execute in minecraft:overworld positioned 1984 75 422 as @e[type=minecraft:marker,tag=dl_story_titan_ape,sort=nearest,limit=1] run tag @s add dl_keep_v16_titan_ape
execute in minecraft:overworld run kill @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=!dl_keep_v16_titan_ape]
execute in minecraft:overworld run tag @e[type=minecraft:marker,tag=dl_keep_v16_titan_ape,tag=dl_story_titan_ape] remove dl_keep_v16_titan_ape
execute in minecraft:overworld positioned 1984 75 422 as @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,sort=nearest,limit=1] run tag @s add dl_keep_v16_titan_ape
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,tag=!dl_keep_v16_titan_ape]
execute in minecraft:overworld run tag @e[type=minecraft:item_display,tag=dl_keep_v16_titan_ape,tag=dl_story_model_titan_ape] remove dl_keep_v16_titan_ape
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,limit=1] item.tag.CustomModelData set value 4001
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,limit=1] transformation.scale set value [17.5f,17.5f,17.5f]
execute in minecraft:overworld positioned 1984 75 422 as @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,sort=nearest,limit=1] run tag @s add dl_keep_v16_titan_ape
execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=!dl_keep_v16_titan_ape]
execute in minecraft:overworld run tag @e[type=minecraft:text_display,tag=dl_keep_v16_titan_ape,tag=dl_story_name_titan_ape] remove dl_keep_v16_titan_ape
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_story_model,tag=!dl_v15]
execute in minecraft:overworld run kill @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=!dl_v15]
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,tag=!dl_v15]
execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=!dl_v15]
execute in minecraft:overworld positioned 1984 75 422 unless entity @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {Tags:["dl_story_npc","dl_story_titan_ape","dl_v15"]}
execute in minecraft:overworld positioned 1984 75 422 unless entity @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,tag=dl_v15,distance=..24] run summon minecraft:item_display 1984 83.53 422 {Tags:["dl_story_model","dl_story_model_titan_ape","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:4001}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[17.5f,17.5f,17.5f]},view_range:128.0f}
execute in minecraft:overworld positioned 1984 75 422 unless entity @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=dl_v15,distance=..24] run summon minecraft:text_display 1984 96.9 422 {Tags:["dl_story_name","dl_story_name_titan_ape","dl_v15"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:128.0f,text:'{"text":"泰坦巨猿","color":"gold","bold":true,"extra":[{"text":"\\n星斗大森林之王·二明","color":"gray","bold":false}]}'}
