scoreboard players add #serial dl_hunt_id 1
scoreboard players operation @s dl_hunt_id = #serial dl_hunt_id
scoreboard players set @s dl_hunt_left 1
tag @s add dl_story_pharmacy_hunt
execute at @s positioned ~2 ~ ~2 run summon minecraft:vindicator ~ ~ ~ {Tags:["dl_hunt_new","dl_story_pharmacy_elite","dl_story_foe"],CustomName:'{"text":"蚀魂执事·追踪刺客","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:240.0d},{Name:"minecraft:generic.attack_damage",Base:16.0d},{Name:"minecraft:generic.movement_speed",Base:0.34d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:240.0f,HandItems:[{id:"minecraft:iron_axe",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty"}
playsound minecraft:entity.vindicator.ambient master @s ~ ~ ~ 1 0.9
title @s title {"text":"蚀魂执事现身","color":"red","bold":true,"italic":false}
title @s subtitle {"text":"击退追踪刺客，再回青禾处","color":"yellow","italic":false}
title @s times 8 50 14
tellraw @s {"text":"【第三章·药庐】你查到的线索惊动了暗中盯梢的蚀魂执事——击败这名追踪刺客！","color":"red","bold":false,"italic":false}
execute at @s in minecraft:overworld run scoreboard players operation @e[tag=dl_hunt_new,distance=..128] dl_hunt_id = @s dl_hunt_id
execute at @s in minecraft:overworld run tag @e[tag=dl_hunt_new,distance=..128] remove dl_hunt_new
