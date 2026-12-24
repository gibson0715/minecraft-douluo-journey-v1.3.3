tag @e[type=!minecraft:player,tag=dl_sg_t4_boss] add dl_sg_t4_p2
effect give @e[type=!minecraft:player,tag=dl_sg_t4_boss] minecraft:speed 99999 1 true
title @s title {"text":"邪魔虎鲸王 · 第二阶段","color":"red","bold":true,"italic":false}
title @s subtitle {"text":"虎鲸冲撞！注意走位，水龙卷即将成形","color":"gold","italic":false}
title @s times 6 40 12
tellraw @s {"text":"【第四考】邪魔虎鲸王发出低鸣，速度暴涨，开始冲撞！","color":"red","italic":false}
particle minecraft:splash ~ ~ ~ 4 1 4 0.2 60
