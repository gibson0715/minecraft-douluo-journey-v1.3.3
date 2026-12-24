title @s title {"text":"『冰碧帝皇蝎』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"极北冰原的冰帝","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】冰碧帝皇蝎 降临 极北之地冰原！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^4 run summon minecraft:ravager ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:110000.0d},{Name:"minecraft:generic.attack_damage",Base:58.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:110000.0f,CustomName:'{"text":"冰碧帝皇蝎","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_ice_scorpion"],DeathLootTable:"douluo:entities/boss_ice_scorpion",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_ice_scorpion"]}
execute at @s positioned ^ ^ ^4 run summon minecraft:item_display ~ ~1.7 ~ {Tags:["dl_boss_model","dl_boss_model_ice_scorpion"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:4004}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[3.4f,3.4f,3.4f]},view_range:64.0f}
playsound douluo:boss_roar_scorpion master @a ~ ~ ~ 1.0 1.0
