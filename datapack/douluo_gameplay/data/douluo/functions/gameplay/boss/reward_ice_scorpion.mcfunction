advancement grant @s only douluo:gameplay/boss/ice_scorpion
scoreboard players add @s dl_gold 70
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 6
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 3
tag @s add dl_relic_19
execute unless dimension douluo:boss_arena run function douluo:gameplay/boss/relic_ice_scorpion
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s [{"text":"◈ 讨伐成功：『冰碧帝皇蝎』！获得 ","italic":false,"color":"gold","bold":true},{"text":"70 金魂币、6 魂环结晶、3 魂骨碎片","italic":false,"color":"aqua"},{"text":"、399,900 年（归位 400,000 年）魂环","italic":false,"color":"light_purple"},{"text":"。","italic":false,"color":"gray"}]
title @s title {"text":"讨 伐 成 功","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"冰碧帝皇蝎","italic":false,"color":"red"}
title @s times 8 45 15
tellraw @a[distance=..80] {"text":"[[DL_POST_WIN:ice_scorpion]]","italic":false,"color":"dark_gray"}
