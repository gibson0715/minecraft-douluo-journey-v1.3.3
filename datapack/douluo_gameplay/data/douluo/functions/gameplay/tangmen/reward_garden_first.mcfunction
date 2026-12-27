scoreboard players add @s dl_gold 100
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚的结晶，锻造与炼药的高级材料","italic":false,"color":"gray"}']}} 8
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可在唐门工坊锻造为百年魂骨匣","italic":false,"color":"gray"}']}} 5
give @s minecraft:snowball{CustomModelData:2431,display:{Name:'{"text":"千年魂骨匣","italic":false,"color":"gold"}',Lore:['{"text":"右键开启：随机获得一块千年年份六部位魂骨","italic":false,"color":"gray"}']}} 2
give @s minecraft:snowball{CustomModelData:2331,display:{Name:'{"text":"仙草·八角玄冰草","italic":false,"color":"aqua"}',Lore:['{"text":"首次炼化：永久护甲 +1","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2332,display:{Name:'{"text":"仙草·烈火杏娇疏","italic":false,"color":"red"}',Lore:['{"text":"首次炼化：永久攻击伤害 +0.5","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2333,display:{Name:'{"text":"仙草·水仙玉肌骨","italic":false,"color":"white"}',Lore:['{"text":"首次炼化：永久移动速度 +1.5%","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2334,display:{Name:'{"text":"仙草·望穿秋水露","italic":false,"color":"dark_aqua"}',Lore:['{"text":"首次炼化：永久最大生命 +1","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2220,display:{Name:'{"text":"仙草·绮罗郁金香","italic":false,"color":"light_purple"}',Lore:['{"text":"首次炼化：永久最大生命 +0.5","italic":false,"color":"gray"}','{"text":"之后可作炼药珍材","italic":false,"color":"gray"}']}} 2
give @s minecraft:snowball{CustomModelData:2335,display:{Name:'{"text":"冰火灵液","italic":false,"color":"aqua"}',Lore:['{"text":"冰火两仪眼凝聚的炼药核心材料","italic":false,"color":"gray"}']}} 3
playsound douluo:true_body master @s ~ ~ ~ 0.7 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s {"text":"◈ 药园守护兽已伏诛！获得 100 金魂币、8 魂环结晶、5 魂骨碎片、千年魂骨匣 ×2、四色仙草各 ×1、绮罗郁金香 ×2、冰火灵液 ×3。","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"药园已开放：与独孤博对话每 10 分钟可采集一轮药草；仙草首次炼化永久生效。","color":"aqua","bold":false,"italic":false}
title @s title {"text":"药 园 开 放","color":"aqua","bold":true}
title @s subtitle {"text":"冰火两仪眼药草可周期采集" ,"color":"yellow"}
title @s times 8 40 12
