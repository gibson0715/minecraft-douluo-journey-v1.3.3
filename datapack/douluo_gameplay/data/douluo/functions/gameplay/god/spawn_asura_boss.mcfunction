tag @s add dl_gt_asura_boss_spawned
execute in douluo:god_realm positioned 0 -20 0 unless entity @e[tag=dl_gt_asura_boss,distance=..256] run summon minecraft:ravager -47.5 -20.0 -25.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:12000.0d},{Name:"minecraft:generic.attack_damage",Base:26.0d},{Name:"minecraft:generic.movement_speed",Base:0.29d},{Name:"minecraft:generic.knockback_resistance",Base:0.75d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:12000.0f,CustomName:'{"text":"修罗剑影","italic":false,"color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_god_boss","dl_gt_boss","dl_gt_asura_boss"]}
title @s title {"text":"修罗剑影 · 现世","color":"dark_red","bold":true}
title @s subtitle {"text":"击败剑冢中的修罗剑影","color":"gold"}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.9 0.72
tag @s remove dl_gt_p2
tag @s remove dl_gt_p3
