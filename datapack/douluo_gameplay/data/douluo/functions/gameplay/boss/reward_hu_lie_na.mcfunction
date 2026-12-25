advancement grant @s only douluo:gameplay/boss/hu_lie_na
scoreboard players add @s dl_gold 35
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 3
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 2
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s [{"text":"◈ 讨伐成功：『胡列娜』！获得 ","italic":false,"color":"gold","bold":true},{"text":"35 金魂币、3 魂环结晶、2 魂骨碎片","italic":false,"color":"aqua"},{"text":"","italic":false,"color":"light_purple"},{"text":"。","italic":false,"color":"gray"}]
title @s title {"text":"讨 伐 成 功","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"胡列娜","italic":false,"color":"red"}
title @s times 8 45 15
tellraw @a[distance=..80] {"text":"[[DL_POST_WIN:hu_lie_na]]","italic":false,"color":"dark_gray"}
