advancement grant @s only douluo:gameplay/boss/tang_chen
advancement grant @s only douluo:gameplay/shalu/killing_domain_awaken
scoreboard players add @s dl_gold 300
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 15
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 8
give @s minecraft:snowball{CustomModelData:2105,dl_year:110000,dl_sp:27,display:{Name:'{"text":"十万年魂环·修罗斗罗·唐晨（110,000年）","italic":false,"color":"red"}',Lore:['{"text":"魂环年份：110,000 年（十万年）","italic":false,"color":"gray"}','{"text":"右键吸收 · 自动占据下一魂环位","italic":false,"color":"gray"}','{"text":"需魂力达到：下一环位 × 10","italic":false,"color":"gray"}']}} 1
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s [{"text":"◈ 讨伐成功：『唐晨』！获得 ","italic":false,"color":"gold","bold":true},{"text":"300 金魂币、15 魂环结晶、8 魂骨碎片","italic":false,"color":"aqua"},{"text":"、一枚魂环","italic":false,"color":"light_purple"},{"text":"。","italic":false,"color":"gray"}]
title @s title {"text":"讨 伐 成 功","italic":false,"color":"gold","bold":true}
title @s subtitle {"text":"唐晨","italic":false,"color":"red"}
title @s times 8 45 15

# v36_killing_domain_awaken
tag @s add dl_killing_domain
tag @s add dl_killing_domain_awakened
tellraw @s {"text":"击败唐晨后，你的杀神领域进一步觉醒：自身力量提升至 II，领域范围扩展至 16 格并附带虚弱 II！","color":"dark_red","bold":true,"italic":false}
tellraw @a[distance=..80] {"text":"[[DL_POST_WIN:tang_chen]]","italic":false,"color":"dark_gray"}
