scoreboard players add #serial dl_hunt_id 1
scoreboard players operation @s dl_hunt_id = #serial dl_hunt_id
scoreboard players set @s dl_hunt_left 2
tag @s add dl_story_archive_hunt
execute at @s positioned ~3 ~ ~1 run summon minecraft:vindicator ~ ~ ~ {Tags:["dl_hunt_new","dl_story_archive_guard","dl_story_foe"],CustomName:'{"text":"档案库守卫","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:300.0d},{Name:"minecraft:generic.attack_damage",Base:16.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:300.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty"}
execute at @s positioned ~-3 ~ ~1 run summon minecraft:evoker ~ ~ ~ {Tags:["dl_hunt_new","dl_story_archive_guard","dl_story_foe"],CustomName:'{"text":"档案库守卫·督察","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:280.0d},{Name:"minecraft:generic.attack_damage",Base:14.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:280.0f,DeathLootTable:"minecraft:empty"}
playsound minecraft:entity.vindicator.ambient master @s ~ ~ ~ 1 0.8
title @s title {"text":"档案库守卫拦截","color":"red","bold":true,"italic":false}
title @s subtitle {"text":"击败 2 名守卫，带着三卷卷宗去见沈墨","color":"yellow","italic":false}
title @s times 8 50 14
tellraw @s {"text":"【第四章·档案库】三卷蚀魂卷宗到手，却触发了内务府暗哨——击败档案库守卫！","color":"red","bold":false,"italic":false}
execute at @s in minecraft:overworld run scoreboard players operation @e[tag=dl_hunt_new,distance=..128] dl_hunt_id = @s dl_hunt_id
execute at @s in minecraft:overworld run tag @e[tag=dl_hunt_new,distance=..128] remove dl_hunt_new
