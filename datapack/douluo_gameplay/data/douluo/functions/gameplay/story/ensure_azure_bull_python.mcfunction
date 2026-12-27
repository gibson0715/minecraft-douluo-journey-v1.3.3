execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python,distance=..64]
execute in minecraft:overworld positioned 1984 74 442 as @e[type=minecraft:marker,tag=dl_story_azure_bull_python,sort=nearest,limit=1,distance=..48] run tag @s add dl_keep_v16_azure_bull_python
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:marker,tag=dl_story_azure_bull_python,tag=!dl_keep_v16_azure_bull_python,distance=..48]
execute in minecraft:overworld positioned 1984 74 442 run tag @e[type=minecraft:marker,tag=dl_keep_v16_azure_bull_python,tag=dl_story_azure_bull_python,distance=..48] remove dl_keep_v16_azure_bull_python
execute in minecraft:overworld positioned 1984 74 442 as @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,sort=nearest,limit=1,distance=..48] run tag @s add dl_keep_v16_azure_bull_python
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,tag=!dl_keep_v16_azure_bull_python,distance=..48]
execute in minecraft:overworld positioned 1984 74 442 run tag @e[type=minecraft:text_display,tag=dl_keep_v16_azure_bull_python,tag=dl_story_name_azure_bull_python,distance=..48] remove dl_keep_v16_azure_bull_python
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_story_model,tag=!dl_v15]
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:marker,tag=dl_story_azure_bull_python,tag=!dl_v15,distance=..48]
execute in minecraft:overworld positioned 1984 74 442 run kill @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,tag=!dl_v15,distance=..48]
execute in minecraft:overworld positioned 1984 74 442 unless entity @e[type=minecraft:marker,tag=dl_story_azure_bull_python,tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {Tags:["dl_story_npc","dl_story_azure_bull_python","dl_v15"]}
execute in minecraft:overworld positioned 1984 74 442 unless entity @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python,tag=dl_v15,distance=..24] run summon minecraft:text_display 1984 96.12 442 {Tags:["dl_story_name","dl_story_name_azure_bull_python","dl_v15"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:128.0f,text:'{"text":"天青牛蟒","color":"gold","bold":true,"extra":[{"text":"\\n星斗大森林帝皇·大明","color":"gray","bold":false}]}'}
