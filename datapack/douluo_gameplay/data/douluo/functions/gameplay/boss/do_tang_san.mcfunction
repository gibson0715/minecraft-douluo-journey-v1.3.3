title @s title {"text":"『唐三』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"史莱克学院·蓝银皇·玄天功传人","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】唐三 降临 史莱克学院·操场（索托城东侧）！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^4 run summon minecraft:vindicator ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:14000.0d},{Name:"minecraft:generic.attack_damage",Base:21.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:14000.0f,CustomName:'{"text":"唐三","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_tang_san"],DeathLootTable:"douluo:entities/boss_tang_san",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_tang_san"]}
execute at @s positioned ^ ^ ^4 run summon minecraft:item_display ~ ~0.47 ~ {Tags:["dl_boss_model","dl_boss_model_tang_san"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7002}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[0.95f,0.95f,0.95f]},view_range:64.0f}
playsound douluo:true_body master @a ~ ~ ~ 0.9 0.8
