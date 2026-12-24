execute in minecraft:overworld positioned 1984 74 442 as @e[type=minecraft:marker,tag=dl_story_azure_bull_python,sort=nearest,limit=1] run tag @s add dl_keep_v16_azure_bull_python
execute in minecraft:overworld run kill @e[type=minecraft:marker,tag=dl_story_azure_bull_python,tag=!dl_keep_v16_azure_bull_python]
execute in minecraft:overworld run tag @e[type=minecraft:marker,tag=dl_keep_v16_azure_bull_python,tag=dl_story_azure_bull_python] remove dl_keep_v16_azure_bull_python
execute in minecraft:overworld positioned 1984 74 442 as @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,sort=nearest,limit=1] run tag @s add dl_keep_v16_azure_bull_python
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,tag=!dl_keep_v16_azure_bull_python]
execute in minecraft:overworld run tag @e[type=minecraft:item_display,tag=dl_keep_v16_azure_bull_python,tag=dl_story_model_azure_bull_python] remove dl_keep_v16_azure_bull_python
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,limit=1] item.tag.CustomModelData set value 4002
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,limit=1] transformation.scale set value [17.5f,17.5f,17.5f]
execute in minecraft:overworld positioned 1984 74 442 as @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,sort=nearest,limit=1] run tag @s add dl_keep_v16_azure_bull_python
execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,tag=!dl_keep_v16_azure_bull_python]
execute in minecraft:overworld run tag @e[type=minecraft:text_display,tag=dl_keep_v16_azure_bull_python,tag=dl_story_name_azure_bull_python] remove dl_keep_v16_azure_bull_python
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_story_model,tag=!dl_v15]
execute in minecraft:overworld run kill @e[type=minecraft:marker,tag=dl_story_azure_bull_python,tag=!dl_v15]
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,tag=!dl_v15]
execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,tag=!dl_v15]
execute in minecraft:overworld positioned 1984 74 442 unless entity @e[type=minecraft:marker,tag=dl_story_azure_bull_python,tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {Tags:["dl_story_npc","dl_story_azure_bull_python","dl_v15"]}
execute in minecraft:overworld positioned 1984 74 442 unless entity @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,tag=dl_v15,distance=..24] run summon minecraft:item_display 1984 82.53 442 {Tags:["dl_story_model","dl_story_model_azure_bull_python","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:4002}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[17.5f,17.5f,17.5f]},view_range:128.0f}
execute in minecraft:overworld positioned 1984 74 442 unless entity @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,tag=dl_v15,distance=..24] run summon minecraft:text_display 1984 96.12 442 {Tags:["dl_story_name","dl_story_name_azure_bull_python","dl_v15"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:128.0f,text:'{"text":"天青牛蟒","color":"gold","bold":true,"extra":[{"text":"\\n星斗大森林帝皇·大明","color":"gray","bold":false}]}'}
