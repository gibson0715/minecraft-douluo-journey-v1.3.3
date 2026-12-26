execute as @s at @s in douluo:seagod_realm run tp @s 96.5 -20.0 115.5 0.0 0
execute in douluo:seagod_realm run summon minecraft:evoker 97.5 -20 101.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:800.0d},{Name:"minecraft:generic.attack_damage",Base:12.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:800.0f,CustomName:'{"text":"海马斗罗","italic":false,"color":"aqua","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_12","dl_sg_guardian","dl_sg_mob"]}
title @s title {"text":"第五考 · 七圣柱守护者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第 1 / 7 位：海马斗罗（圣柱守护者）","color":"gold","italic":false}
title @s times 6 40 12
tellraw @s {"text":"【第五考·挑战圣柱守护者】第 1 / 7 位：海马斗罗 已在圣柱前等候。","color":"aqua","italic":false}
