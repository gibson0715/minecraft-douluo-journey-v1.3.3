title @s title {"text":"『天青牛蟒』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"星斗大森林帝皇·大明","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】天青牛蟒 降临 星斗大森林·中心湖（星斗大森林深处）！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
kill @e[type=minecraft:item_display,tag=dl_story_model_azure_bull_python]
kill @e[type=minecraft:text_display,tag=dl_story_name_azure_bull_python]
kill @e[type=minecraft:marker,tag=dl_story_azure_bull_python]
execute at @s positioned ^ ^ ^10 run summon minecraft:magma_cube ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:23800.0d},{Name:"minecraft:generic.attack_damage",Base:64.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:23800.0f,CustomName:'{"text":"天青牛蟒","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Size:40,NoAI:1b,Tags:["dl_boss","dl_boss_azure_bull_python","dl_personal_reward"],DeathLootTable:"douluo:entities/boss_azure_bull_python",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^10 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_azure_bull_python"]}
execute at @s positioned ^ ^ ^10 run summon minecraft:item_display ~ ~8.53 ~ {Tags:["dl_boss_model","dl_boss_model_azure_bull_python"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:4002}},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[17.5f,17.5f,17.5f]},view_range:64.0f}
playsound douluo:boss_roar_dragon master @a ~ ~ ~ 1.0 1.0
