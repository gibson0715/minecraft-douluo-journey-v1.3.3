execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_sg_trident_display]
playsound douluo:true_body master @a ~ ~ ~ 1.0 1.0
particle minecraft:glow ~ ~1 ~ 2 2 2 0.2 80
title @s title {"text":"海 神 三 叉 戟","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"神器认可 · 原重十万八千斤","color":"gold","italic":false}
title @s times 8 60 18
give @s minecraft:trident{display:{Name:'{"text":"海神三叉戟","italic":false,"color":"aqua","bold":true}',Lore:['{"text":"海神传承神器 · 原重十万八千斤","italic":false,"color":"gray"}','{"text":"在考核者手中只余百斤之重，却可发挥原本之威","italic":false,"color":"gray"}']},Enchantments:[{id:"minecraft:loyalty",lvl:3s},{id:"minecraft:riptide",lvl:3s},{id:"minecraft:channeling",lvl:1s},{id:"minecraft:unbreaking",lvl:5s}],Unbreakable:1b,HideFlags:127} 1
tellraw @s {"text":"你握住了海神三叉戟——十万八千斤的神器在你手中轻若百斤，戟身泛起海蓝色神光。第七考，通过！","color":"aqua","italic":false}
function douluo:gameplay/seagod/pass
