title @s title {"text":"『唐晨』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"杀戮之王·修罗斗罗","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】唐晨 降临 杀戮之都·杀神祭坛（需百胜）！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^4 run summon minecraft:wither_skeleton ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:105000.0d},{Name:"minecraft:generic.attack_damage",Base:55.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:105000.0f,CustomName:'{"text":"唐晨","italic":false,"color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_tang_chen"],DeathLootTable:"douluo:entities/boss_tang_chen",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_tang_chen"]}
execute at @s positioned ^ ^ ^4 run summon minecraft:item_display ~ ~0.5 ~ {Tags:["dl_boss_model","dl_boss_model_tang_chen"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:7019}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.0f,1.0f,1.0f]},view_range:64.0f}
playsound douluo:true_body master @a ~ ~ ~ 0.9 0.8
