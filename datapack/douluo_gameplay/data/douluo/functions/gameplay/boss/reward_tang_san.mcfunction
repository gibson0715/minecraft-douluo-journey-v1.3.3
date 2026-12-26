advancement grant @s only douluo:gameplay/boss/tang_san
scoreboard players add @s dl_gold 80
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 6
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 3
tag @s add dl_relic_28
execute unless dimension douluo:boss_arena run function douluo:gameplay/boss/relic_tang_san
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s [{"text":"◈ 讨伐成功：『唐三』！获得 ","italic":false,"color":"gold","bold":true},{"text":"80 金魂币、6 魂环结晶、3 魂骨碎片","italic":false,"color":"aqua"},{"text":"、80,000 年试炼赠环","italic":false,"color":"light_purple"},{"text":"。","italic":false,"color":"gray"}]
title @s title {"text":"讨 伐 成 功","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"唐三","italic":false,"color":"red"}
title @s times 8 45 15
tag @s add dl_xuantian
scoreboard players set @s dl_xtg 1
tellraw @s {"text":"◈ 玄天功 · 已习得：此后每次修炼修为 +5，冷却缩短至 2 秒（永久生效）。","italic":false,"color":"light_purple","bold":true}
playsound douluo:true_body master @s ~ ~ ~ 1.0 1.35
particle minecraft:electric_spark ~ ~1 ~ 1.2 1.2 1.2 0.2 40
tellraw @a[distance=..80] {"text":"[[DL_POST_WIN:tang_san]]","italic":false,"color":"dark_gray"}
