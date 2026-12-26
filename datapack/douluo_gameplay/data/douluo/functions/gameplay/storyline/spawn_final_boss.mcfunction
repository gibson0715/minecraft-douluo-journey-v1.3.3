tag @s add dl_story_boss_fight
scoreboard players set @s dl_story 13
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]
execute at @s positioned ^ ^ ^5 run summon minecraft:husk ~ ~ ~ {Tags:["dl_scene_trial_10","dl_story_boss","dl_v35"],CustomName:'{"text":"蚀魂化身·夜溟","color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:500.0d},{Name:"minecraft:generic.attack_damage",Base:18.0d},{Name:"minecraft:generic.movement_speed",Base:0.3d},{Name:"minecraft:generic.knockback_resistance",Base:0.6d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:500.0f,HandItems:[{id:"minecraft:netherite_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}],Passengers:[{id:"minecraft:item_display",Tags:["dl_story_boss_model","dl_v35"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7042}},transformation:{translation:[0f,-0.6125f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.5f,1.5f,1.5f]},view_range:48.0f}]}
playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.8 0.7
title @s title {"text":"蚀魂化身·夜溟","color":"dark_red","bold":true}
title @s subtitle {"text":"击败它，终结蚀魂计划","color":"red"}
tellraw @s {"text":"===== 终章 · 腥红之核 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"黑市深处的血雾骤然翻涌，蚀魂化身·夜溟（500 点生命）挡在你面前。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"【任务】击败蚀魂化身·夜溟。","color":"red","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
