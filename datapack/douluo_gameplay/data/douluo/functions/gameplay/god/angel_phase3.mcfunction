tag @e[tag=dl_gt_angel_boss,distance=..256,limit=1] add dl_gt_p3
execute in douluo:god_realm run summon minecraft:vex 41.5 -20.0 -23.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:260.0d},{Name:"minecraft:generic.attack_damage",Base:11.0d},{Name:"minecraft:generic.movement_speed",Base:0.4d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:260.0f,CustomName:'{"text":"堕天使羽卫","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_25","dl_gt_add","dl_gt_boss_add","dl_gt_angel_add"]}
execute in douluo:god_realm run summon minecraft:vex 55.5 -20.0 -9.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:260.0d},{Name:"minecraft:generic.attack_damage",Base:11.0d},{Name:"minecraft:generic.movement_speed",Base:0.4d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:260.0f,CustomName:'{"text":"堕天使羽卫","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_25","dl_gt_add","dl_gt_boss_add","dl_gt_angel_add"]}
execute in douluo:god_realm run effect give @e[type=!minecraft:player,tag=dl_gt_angel_boss,distance=..256] minecraft:speed 999999 1 true
execute in douluo:god_realm run effect give @e[type=!minecraft:player,tag=dl_gt_angel_boss,distance=..256] minecraft:strength 999999 1 true
playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 1.0 0.7
particle minecraft:flame 48.5 -18.0 -16.5 10 2.0 10 0.05 80 normal
title @s title {"text":"狂 暴 阶 段","color":"red","bold":true}
title @s subtitle {"text":"圣光转炽——堕天使幻影展开灭光形态！","color":"white"}
title @s times 6 45 14
tellraw @s {"text":"【天使圣殿】圣光转炽——堕天使幻影展开灭光形态！ 远离中心 13 格会持续受伤，尽量贴身缠斗。","color":"red","italic":false}
