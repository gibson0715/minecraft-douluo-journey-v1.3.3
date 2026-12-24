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
