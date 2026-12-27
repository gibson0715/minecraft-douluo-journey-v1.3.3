tag @s add dl_gt_angel_boss_spawned
execute in douluo:god_realm positioned 0 -20 0 unless entity @e[tag=dl_gt_angel_boss,distance=..256] run summon minecraft:ravager 48.5 -20.0 -27.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:12000.0d},{Name:"minecraft:generic.attack_damage",Base:24.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.knockback_resistance",Base:0.75d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:12000.0f,CustomName:'{"text":"堕天使幻影","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_god_boss","dl_gt_boss","dl_gt_angel_boss"]}
title @s title {"text":"堕天使幻影 · 降 临","color":"gold","bold":true}
title @s subtitle {"text":"以圣光驱散堕天使的暗影","color":"yellow"}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.9 0.92
tag @s remove dl_gt_p2
tag @s remove dl_gt_p3
