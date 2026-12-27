execute unless data storage douluo:seagod {built:1b,layout:141} run return 0
execute unless entity @s[tag=dl_sg_active,tag=dl_sg_t7,scores={dl_seagod=7,dl_seagod_p=3}] run return 0
execute unless dimension douluo:seagod_realm run return 0
execute positioned -95.5 -17 115.5 unless entity @s[distance=..4.5] run return 0
execute positioned -95.5 -17 115.5 unless entity @e[type=minecraft:marker,tag=dl_sg_altar_marker,distance=..0.05] run return 0
execute positioned -95.5 -17 115.5 if entity @e[type=!minecraft:player,tag=dl_sg_t7_wave,distance=..50] run return 0
execute unless entity @s[gamemode=!spectator,scores={dl_sg_dead=0,dl_sg_quit=0}] run return 0
execute positioned -95.5 -17 115.5 unless entity @e[type=minecraft:interaction,tag=dl_sg_trident_click,distance=..0.05] run return 0
tag @s remove dl_sg_t7
scoreboard players set @s dl_sg_glow 3
tag @s add dl_sg_pulled
execute positioned -95.5 -17 115.5 run kill @e[type=minecraft:interaction,tag=dl_sg_trident_click,distance=..0.05]
playsound douluo:true_body master @a[distance=..32] ~ ~ ~ 1.0 1.0
particle minecraft:glow ~ ~1 ~ 2 2 2 0.2 80
title @s title {"text":"海 神 三 叉 戟","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"神器认可 · 原重十万八千斤","color":"gold","italic":false}
title @s times 8 60 18
give @s minecraft:trident{display:{Name:'{"text":"海神三叉戟","italic":false,"color":"aqua","bold":true}',Lore:['{"text":"海神传承神器 · 原重十万八千斤","italic":false,"color":"gray"}','{"text":"在考核者手中只余百斤之重，却可发挥原本之威","italic":false,"color":"gray"}']},Enchantments:[{id:"minecraft:loyalty",lvl:3s},{id:"minecraft:riptide",lvl:3s},{id:"minecraft:channeling",lvl:1s},{id:"minecraft:unbreaking",lvl:5s}],Unbreakable:1b,HideFlags:127} 1
tellraw @s {"text":"你握住了海神三叉戟——十万八千斤的神器在你手中轻若百斤，戟身泛起海蓝色神光。第七考，通过！","color":"aqua","italic":false}
function douluo:gameplay/seagod/pass
