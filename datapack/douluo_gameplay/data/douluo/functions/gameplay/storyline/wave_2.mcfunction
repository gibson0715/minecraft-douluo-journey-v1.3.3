scoreboard players add #serial dl_hunt_id 1
scoreboard players operation @s dl_hunt_id = #serial dl_hunt_id
scoreboard players set @s dl_hunt_left 3
execute at @s positioned ~4 ~ ~0 run summon minecraft:husk ~ ~ ~ {Tags:["dl_hunt_new","dl_story_foe","dl_v35"],CustomName:'{"text":"蚀魂卫·精锐","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:150.0d},{Name:"minecraft:generic.attack_damage",Base:14.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:150.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
execute at @s positioned ~-4 ~ ~0 run summon minecraft:husk ~ ~ ~ {Tags:["dl_hunt_new","dl_story_foe","dl_v35"],CustomName:'{"text":"蚀魂卫·精锐","color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:150.0d},{Name:"minecraft:generic.attack_damage",Base:14.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.follow_range",Base:40.0d}],Health:150.0f,HandItems:[{id:"minecraft:iron_sword",Count:1b},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],DeathLootTable:"minecraft:empty",ActiveEffects:[{Id:12b,Amplifier:0b,Duration:999999,ShowParticles:0b}]}
execute at @s positioned ~0 ~ ~-4 run summon minecraft:evoker ~ ~ ~ {Tags:["dl_hunt_new","dl_story_foe","dl_v35"],CustomName:'{"text":"蚀魂执事","color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,NoAI:0b,Attributes:[{Name:"minecraft:generic.max_health",Base:320.0d},{Name:"minecraft:generic.attack_damage",Base:16.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:320.0f,DeathLootTable:"minecraft:empty"}
tag @s add dl_story_clear_tag
playsound minecraft:entity.evoker.ambient master @s ~ ~ ~ 1 0.8
title @s title {"text":"第三处营地 · 精英","color":"dark_red","bold":true,"italic":false}
title @s subtitle {"text":"击败 2 名精锐与精英蚀魂执事","color":"yellow","italic":false}
title @s times 8 45 12
execute at @s in minecraft:overworld run scoreboard players operation @e[tag=dl_hunt_new,distance=..128] dl_hunt_id = @s dl_hunt_id
execute at @s in minecraft:overworld run tag @e[tag=dl_hunt_new,distance=..128] remove dl_hunt_new
