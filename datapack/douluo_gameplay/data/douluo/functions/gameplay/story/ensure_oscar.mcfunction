execute in minecraft:overworld positioned -496 68 661 as @e[type=minecraft:marker,tag=dl_story_oscar,sort=nearest,limit=1] run tag @s add dl_keep_v16_oscar
execute in minecraft:overworld run kill @e[type=minecraft:marker,tag=dl_story_oscar,tag=!dl_keep_v16_oscar]
execute in minecraft:overworld run tag @e[type=minecraft:marker,tag=dl_keep_v16_oscar,tag=dl_story_oscar] remove dl_keep_v16_oscar
execute in minecraft:overworld positioned -496 68 661 as @e[type=minecraft:item_display,tag=dl_story_model_oscar,sort=nearest,limit=1] run tag @s add dl_keep_v16_oscar
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=dl_story_model_oscar,tag=!dl_keep_v16_oscar]
execute in minecraft:overworld run tag @e[type=minecraft:item_display,tag=dl_keep_v16_oscar,tag=dl_story_model_oscar] remove dl_keep_v16_oscar
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_oscar,limit=1] item.tag.CustomModelData set value 7007
execute in minecraft:overworld run data modify entity @e[type=minecraft:item_display,tag=dl_story_model_oscar,limit=1] transformation.scale set value [0.95f,0.95f,0.95f]
execute in minecraft:overworld positioned -496 68 661 as @e[type=minecraft:text_display,tag=dl_story_name_oscar,sort=nearest,limit=1] run tag @s add dl_keep_v16_oscar
execute in minecraft:overworld run kill @e[type=minecraft:text_display,tag=dl_story_name_oscar,tag=!dl_keep_v16_oscar]
execute in minecraft:overworld run tag @e[type=minecraft:text_display,tag=dl_keep_v16_oscar,tag=dl_story_name_oscar] remove dl_keep_v16_oscar
execute in minecraft:overworld positioned -496 68 661 unless entity @e[type=minecraft:marker,tag=dl_story_oscar,tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {Tags:["dl_story_npc","dl_story_oscar","dl_v15"]}
execute in minecraft:overworld positioned -496 68 661 unless entity @e[type=minecraft:item_display,tag=dl_story_model_oscar,tag=dl_v15,distance=..24] run summon minecraft:item_display -496 68.47 661 {Tags:["dl_story_model","dl_story_model_oscar","dl_v15"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7007}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[0.95f,0.95f,0.95f]},view_range:32.0f}
execute in minecraft:overworld positioned -496 68 661 unless entity @e[type=minecraft:text_display,tag=dl_story_name_oscar,tag=dl_v15,distance=..24] run summon minecraft:text_display -496 70.18 661 {Tags:["dl_story_name","dl_story_name_oscar","dl_v15"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:32.0f,text:'{"text":"奥斯卡","color":"gold","bold":true,"extra":[{"text":"\\n史莱克七怪·食物系魂师","color":"gray","bold":false}]}'}
