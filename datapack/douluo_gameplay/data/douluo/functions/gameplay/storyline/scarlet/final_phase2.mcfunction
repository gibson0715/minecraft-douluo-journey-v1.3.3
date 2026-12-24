tag @e[type=!minecraft:player,tag=dl_story_boss] add dl_story_boss_p2
effect give @e[type=!minecraft:player,tag=dl_story_boss] minecraft:speed 99999 1 true
execute in douluo:scarlet_altar run summon minecraft:husk 4.5 -20 6.5 {Tags:["dl_story_tentacle"],CustomName:'{"text":"魂核触手","color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:300.0d},{Name:"minecraft:generic.attack_damage",Base:12.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:300.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
execute in douluo:scarlet_altar run summon minecraft:husk -3.5 -20 6.5 {Tags:["dl_story_tentacle"],CustomName:'{"text":"魂核触手","color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:300.0d},{Name:"minecraft:generic.attack_damage",Base:12.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:300.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
title @s title {"text":"夜溟 · 第二阶段","color":"red","bold":true,"italic":false}
title @s subtitle {"text":"魂核触手破土而出！先清触手或直取本体","color":"gold","italic":false}
title @s times 6 45 14
tellraw @s {"text":"【终章】夜溟的人形幻影碎裂，腥红魂核暴露真身，两条魂核触手从祭坛裂缝中钻出！","color":"red","bold":false,"italic":false}
particle minecraft:angry_villager 0 -19 -4 3 1 3 0.1 40
