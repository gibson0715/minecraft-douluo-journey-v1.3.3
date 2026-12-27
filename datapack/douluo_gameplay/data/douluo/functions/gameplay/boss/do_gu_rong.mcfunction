title @s title {"text":"『古榕』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"骨斗罗·七宝琉璃宗守护者","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】古榕 降临 七宝琉璃宗！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^4 run summon minecraft:stray ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:9400.0d},{Name:"minecraft:generic.attack_damage",Base:27.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:9400.0f,CustomName:'{"text":"古榕","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_gu_rong"],DeathLootTable:"douluo:entities/boss_gu_rong",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_gu_rong"]}
playsound douluo:true_body master @a ~ ~ ~ 0.9 0.8
