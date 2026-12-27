scoreboard players add #serial dl_hunt_id 1
scoreboard players operation @s dl_hunt_id = #serial dl_hunt_id
scoreboard players set @s dl_hunt_left 3
scoreboard players set @s dl_story_clue 0
tag @s add dl_ch1_track
execute in minecraft:overworld run summon minecraft:husk -1824 67 542 {Tags:["dl_hunt_new","dl_story_ch1_foe","dl_story_foe"],CustomName:'{"text":"蚀魂哨兵","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:80.0d},{Name:"minecraft:generic.attack_damage",Base:10.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:80.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
execute in minecraft:overworld run summon minecraft:husk -1814 67 543 {Tags:["dl_hunt_new","dl_story_ch1_foe","dl_story_foe"],CustomName:'{"text":"蚀魂哨兵","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:80.0d},{Name:"minecraft:generic.attack_damage",Base:10.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:80.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
execute in minecraft:overworld run summon minecraft:husk -1818 67 547 {Tags:["dl_hunt_new","dl_story_ch1_foe","dl_story_foe"],CustomName:'{"text":"蚀魂哨兵","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:80.0d},{Name:"minecraft:generic.attack_damage",Base:10.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:80.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
playsound minecraft:entity.husk.ambient master @s ~ ~ ~ 1 0.9
title @s title {"text":"蚀魂哨兵现身","color":"red","bold":true,"italic":false}
title @s subtitle {"text":"追踪痕迹 · 击退 3 名蚀魂哨兵","color":"yellow","italic":false}
title @s times 8 50 14
tellraw @s {"text":"【第一章·血信】三处痕迹都指向村口树后的埋伏——3 名蚀魂哨兵现身！击退他们再回阿七处接信。","color":"red","bold":false,"italic":false}
execute at @s in minecraft:overworld run scoreboard players operation @e[tag=dl_hunt_new,distance=..128] dl_hunt_id = @s dl_hunt_id
execute at @s in minecraft:overworld run tag @e[tag=dl_hunt_new,distance=..128] remove dl_hunt_new
