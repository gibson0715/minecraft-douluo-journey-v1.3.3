tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t4
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t4_boss,distance=..50]
function douluo:gameplay/seagod/open_round
summon minecraft:ravager 143.5 -20 40.5 {NoAI:1b,Attributes:[{Name:"minecraft:generic.max_health",Base:6000.0d},{Name:"minecraft:generic.attack_damage",Base:20.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.70d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:6000.0f,CustomName:'{"text":"邪魔虎鲸王","italic":false,"color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_11","dl_sg_t4_boss","dl_sg_mob","dl_sg_new"]}
function douluo:gameplay/seagod/bind_round
tag @s add dl_sg_t4_spawned
execute as @s at @s in douluo:seagod_realm run tp @s 143.5 -20.0 58.5 180.0 0
title @s title {"text":"第四考 · 巅峰鲨鲸之战","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第四岛 · 三阶段邪魔虎鲸王 · 斩杀它","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第四考·巅峰鲨鲸之战】第四岛。邪魔虎鲸王已被魔魂大白鲨群逼入礁场！注意它的三阶段变化：正面冲撞 → 破浪提速 → 内圈避险。","color":"aqua","italic":false}
