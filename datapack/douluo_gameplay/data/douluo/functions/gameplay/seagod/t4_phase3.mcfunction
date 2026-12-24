tag @e[type=!minecraft:player,tag=dl_sg_t4_boss] add dl_sg_t4_p3
effect give @e[type=!minecraft:player,tag=dl_sg_t4_boss] minecraft:strength 99999 1 true
effect give @e[type=!minecraft:player,tag=dl_sg_t4_boss] minecraft:resistance 99999 0 true
title @s title {"text":"邪魔虎鲸王 · 狂暴","color":"dark_red","bold":true,"italic":false}
title @s subtitle {"text":"最后阶段！全力击败它！","color":"gold","italic":false}
title @s times 6 40 12
tellraw @s {"text":"【第四考】邪魔虎鲸王浑身赤红，掀起狂暴水龙卷——最后一搏！","color":"dark_red","italic":false}
particle minecraft:cloud ~ ~ ~ 5 2 5 0.3 80
