advancement grant @s only douluo:gameplay/boss/tang_chen
advancement grant @s only douluo:gameplay/shalu/killing_domain_awaken
scoreboard players add @s dl_gold 300
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 15
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 8
tag @s add dl_relic_27
execute unless dimension douluo:boss_arena run function douluo:gameplay/boss/relic_tang_chen
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s [{"text":"◈ 讨伐成功：『唐晨』！获得 ","italic":false,"color":"gold","bold":true},{"text":"300 金魂币、15 魂环结晶、8 魂骨碎片","italic":false,"color":"aqua"},{"text":"、110,000 年试炼赠环","italic":false,"color":"light_purple"},{"text":"。","italic":false,"color":"gray"}]
title @s title {"text":"讨 伐 成 功","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"唐晨","italic":false,"color":"red"}
title @s times 8 45 15

# v36_killing_domain_awaken
tag @s add dl_killing_domain
tag @s add dl_killing_domain_awakened
tellraw @s {"text":"击败唐晨后，你的杀神领域进一步觉醒：自身力量提升至 II，领域范围扩展至 16 格并附带虚弱 II！","color":"dark_red","bold":true,"italic":false}
tellraw @a[distance=..80] {"text":"[[DL_POST_WIN:tang_chen]]","italic":false,"color":"dark_gray"}
