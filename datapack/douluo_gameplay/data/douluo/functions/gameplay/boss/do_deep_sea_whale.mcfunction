title @s title {"text":"『深海魔鲸王』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"无尽深海之主","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】深海魔鲸王 降临 瀚海城港口外的近海！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^6 run summon minecraft:elder_guardian ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:32500.0d},{Name:"minecraft:generic.attack_damage",Base:78.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:32500.0f,CustomName:'{"text":"深海魔鲸王","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_deep_sea_whale","dl_personal_reward"],DeathLootTable:"douluo:entities/boss_deep_sea_whale",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^6 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_deep_sea_whale"]}
playsound douluo:boss_roar_whale master @a ~ ~ ~ 1.0 1.0
