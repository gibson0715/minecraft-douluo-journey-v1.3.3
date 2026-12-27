execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,tag=dl_story_model_titan_ape,distance=..64]
execute in minecraft:overworld positioned 1984 75 422 as @e[type=minecraft:marker,tag=dl_story_titan_ape,sort=nearest,limit=1,distance=..48] run tag @s add dl_keep_v16_titan_ape
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=!dl_keep_v16_titan_ape,distance=..48]
execute in minecraft:overworld positioned 1984 75 422 run tag @e[type=minecraft:marker,tag=dl_keep_v16_titan_ape,tag=dl_story_titan_ape,distance=..48] remove dl_keep_v16_titan_ape
execute in minecraft:overworld positioned 1984 75 422 as @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,sort=nearest,limit=1,distance=..48] run tag @s add dl_keep_v16_titan_ape
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=!dl_keep_v16_titan_ape,distance=..48]
execute in minecraft:overworld positioned 1984 75 422 run tag @e[type=minecraft:text_display,tag=dl_keep_v16_titan_ape,tag=dl_story_name_titan_ape,distance=..48] remove dl_keep_v16_titan_ape
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_sx_model]
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_zhen_model]
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:item_display,distance=..48,tag=dl_story_model,tag=!dl_v15]
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=!dl_v15,distance=..48]
execute in minecraft:overworld positioned 1984 75 422 run kill @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=!dl_v15,distance=..48]
execute in minecraft:overworld positioned 1984 75 422 unless entity @e[type=minecraft:marker,tag=dl_story_titan_ape,tag=dl_v15,distance=..10] run summon minecraft:marker ~ ~ ~ {Tags:["dl_story_npc","dl_story_titan_ape","dl_v15"]}
execute in minecraft:overworld positioned 1984 75 422 unless entity @e[type=minecraft:text_display,tag=dl_story_name_titan_ape,tag=dl_v15,distance=..24] run summon minecraft:text_display 1984 96.9 422 {Tags:["dl_story_name","dl_story_name_titan_ape","dl_v15"],billboard:"center",alignment:"center",default_background:0b,background:0,shadow:1b,see_through:0b,view_range:128.0f,text:'{"text":"泰坦巨猿","color":"gold","bold":true,"extra":[{"text":"\\n星斗大森林之王·二明","color":"gray","bold":false}]}'}
