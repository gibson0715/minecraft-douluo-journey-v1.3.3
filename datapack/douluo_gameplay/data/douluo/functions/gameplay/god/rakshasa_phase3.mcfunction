tag @e[tag=dl_gt_rakshasa_boss,distance=..256,limit=1] add dl_gt_p3
execute in douluo:god_realm run summon minecraft:wither_skeleton -37.5 -20.0 35.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:300.0d},{Name:"minecraft:generic.attack_damage",Base:13.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:300.0f,CustomName:'{"text":"罗刹魔仆","italic":false,"color":"dark_purple","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_25","dl_gt_add","dl_gt_boss_add","dl_gt_rakshasa_add"]}
execute in douluo:god_realm run summon minecraft:wither_skeleton -23.5 -20.0 49.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:300.0d},{Name:"minecraft:generic.attack_damage",Base:13.0d},{Name:"minecraft:generic.movement_speed",Base:0.32d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:300.0f,CustomName:'{"text":"罗刹魔仆","italic":false,"color":"dark_purple","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_scene_trial_25","dl_gt_add","dl_gt_boss_add","dl_gt_rakshasa_add"]}
execute in douluo:god_realm run effect give @e[type=!minecraft:player,tag=dl_gt_rakshasa_boss,distance=..256] minecraft:speed 999999 1 true
execute in douluo:god_realm run effect give @e[type=!minecraft:player,tag=dl_gt_rakshasa_boss,distance=..256] minecraft:strength 999999 1 true
playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 1.0 0.7
particle minecraft:flame -30.5 -18.0 42.5 10 2.0 10 0.05 80 normal
title @s title {"text":"狂 暴 阶 段","color":"red","bold":true}
title @s subtitle {"text":"魔渊沸腾——罗刹魔影进入吞魂形态！","color":"white"}
title @s times 6 45 14
tellraw @s {"text":"【罗刹魔殿】魔渊沸腾——罗刹魔影进入吞魂形态！ 远离中心 13 格会持续受伤，尽量贴身缠斗。","color":"red","italic":false}
