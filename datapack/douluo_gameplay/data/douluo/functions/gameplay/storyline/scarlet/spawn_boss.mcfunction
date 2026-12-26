execute at @s run kill @e[type=!minecraft:player,tag=dl_story_boss,distance=..120]
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_boss_model,distance=..120]
execute at @s run kill @e[type=!minecraft:player,tag=dl_story_tentacle,distance=..120]
execute in douluo:scarlet_altar run summon minecraft:husk 0.5 -20 2.5 {Tags:["dl_scene_trial_10","dl_story_boss","dl_story_boss_p1"],CustomName:'{"text":"蚀魂化身·夜溟","color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:2400.0d},{Name:"minecraft:generic.attack_damage",Base:20.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:2400.0f,HandItems:[{id:"minecraft:netherite_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}],Passengers:[{id:"minecraft:item_display",Tags:["dl_story_boss_model"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7042}},transformation:{translation:[0f,-0.6125f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.5f,1.5f,1.5f]},view_range:48.0f}]}
playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.9 0.7
title @s title {"text":"蚀魂化身·夜溟","color":"dark_red","bold":true,"italic":false}
title @s subtitle {"text":"腥红祭坛 · 三阶段决战","color":"red","italic":false}
title @s times 8 55 16
tellraw @s {"text":"===== 终章 · 腥红之核 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"三枚魂核碎片尽毁，腥红祭坛的裂隙轰然洞开。夜溟立于祭坛中央，血雾凝成三重杀意。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"【任务】击败三阶段蚀魂化身·夜溟：人形幻影 → 魂核触手 → 狂暴。","color":"red","bold":false,"italic":false}
