execute as @s at @s in douluo:seagod_realm run tp @s -11.5 -20 2.5 0 0
execute in douluo:seagod_realm run summon minecraft:evoker -14 -20 3 {Attributes:[{Name:"minecraft:generic.max_health",Base:2400.0d},{Name:"minecraft:generic.attack_damage",Base:15.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:2400.0f,CustomName:'{"text":"海幻斗罗","italic":false,"color":"aqua","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_17","dl_sg_guardian","dl_sg_mob"]}
title @s title {"text":"第五考 · 七圣柱守护者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第 6 / 7 位：海幻斗罗（海幻圣柱）","color":"gold","italic":false}
title @s times 6 40 12
tellraw @s {"text":"【第五考·挑战圣柱守护者】第 6 / 7 位：海幻斗罗 已在圣柱前等候。击败全部七位守护者即可通过。","color":"aqua","italic":false}
