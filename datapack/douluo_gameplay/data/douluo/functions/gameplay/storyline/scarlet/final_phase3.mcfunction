tag @e[type=!minecraft:player,tag=dl_story_boss] add dl_story_boss_p3
effect give @e[type=!minecraft:player,tag=dl_story_boss] minecraft:strength 99999 1 true
effect give @e[type=!minecraft:player,tag=dl_story_boss] minecraft:resistance 99999 0 true
title @s title {"text":"夜溟 · 狂暴","color":"dark_red","bold":true,"italic":false}
title @s subtitle {"text":"最后的疯狂！终结蚀魂计划！","color":"red","italic":false}
title @s times 6 45 14
tellraw @s {"text":"【终章】腥红魂核开始崩裂，夜溟进入狂暴并疯狂反扑——最后一击！","color":"dark_red","bold":false,"italic":false}
particle minecraft:dust 0.7 0.05 0.05 1.5 0 -19 -4 4 2 4 0.2 80
