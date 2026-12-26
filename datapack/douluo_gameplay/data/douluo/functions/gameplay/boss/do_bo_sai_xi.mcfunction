title @s title {"text":"『波塞西』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"海神岛大祭司","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】波塞西 降临 海神岛·海神殿！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^4 run summon minecraft:evoker ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:17000.0d},{Name:"minecraft:generic.attack_damage",Base:43.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:17000.0f,CustomName:'{"text":"波塞西","italic":false,"color":"red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_bo_sai_xi","dl_personal_reward"],DeathLootTable:"douluo:entities/boss_bo_sai_xi",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_bo_sai_xi"]}
execute at @s positioned ^ ^ ^4 run summon minecraft:item_display ~ ~0.5 ~ {Tags:["dl_boss_model","dl_boss_model_bo_sai_xi"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7011}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.0f,1.0f,1.0f]},view_range:64.0f}
playsound douluo:true_body master @a ~ ~ ~ 0.9 0.8
