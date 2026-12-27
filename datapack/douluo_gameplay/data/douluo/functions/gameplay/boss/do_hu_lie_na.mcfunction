title @s title {"text":"『胡列娜』","italic":false,"color":"red","bold":true}
title @s subtitle {"text":"武魂殿黄金一代·妖狐","italic":false,"color":"gold"}
title @s times 8 45 15
tellraw @a [{"text":"【Boss 挑战】胡列娜 降临 武魂城大广场 / 教皇殿前！附近 80 格内的玩家均可参与，击败后各自获得奖励。","italic":false,"color":"red"}]
execute at @s positioned ^ ^ ^4 run summon minecraft:vindicator ~ ~ ~ {Attributes:[{Name:"minecraft:generic.max_health",Base:2800.0d},{Name:"minecraft:generic.attack_damage",Base:14.0d},{Name:"minecraft:generic.movement_speed",Base:0.30d},{Name:"minecraft:generic.knockback_resistance",Base:0.7d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:2800.0f,CustomName:'{"text":"胡列娜","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,Silent:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],Tags:["dl_boss","dl_boss_hu_lie_na"],DeathLootTable:"douluo:entities/boss_hu_lie_na",DeathLootTableSeed:0L,HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f]}
execute at @s positioned ^ ^ ^4 run summon minecraft:marker ~ ~ ~ {Tags:["dl_boss_anchor","dl_boss_anchor_hu_lie_na"]}
playsound douluo:true_body master @a ~ ~ ~ 0.9 0.8
