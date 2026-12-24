scoreboard players set @s dl_tm_story 5
scoreboard players set @s dl_tm_fight 0
scoreboard players set @s dl_tm_harvest 0
tag @s remove dl_nofly
scoreboard players set @s dl_tm_passive 7
scoreboard players set @s dl_herb_mask 31
advancement grant @s only douluo:gameplay/tangmen/enter
advancement grant @s only douluo:gameplay/tangmen/quest
advancement grant @s only douluo:gameplay/tangmen/trial_win
advancement grant @s only douluo:gameplay/tangmen/garden_win
advancement grant @s only douluo:gameplay/tangmen/harvest
give @s minecraft:snowball{CustomModelData:2320,display:{Name:'{"text":"唐门·秘境令","italic":false,"color":"yellow"}',Lore:['{"text":"右键传送至唐门秘境（不消耗）","italic":false,"color":"gray"}']}} 1
scoreboard players add @s dl_gold 500
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚的结晶，锻造与炼药的高级材料","italic":false,"color":"gray"}']}} 30
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可在唐门工坊锻造为百年魂骨匣","italic":false,"color":"gray"}']}} 30
give @s minecraft:snowball{CustomModelData:2330,display:{Name:'{"text":"普通药草","italic":false,"color":"green"}',Lore:['{"text":"冰火两仪眼药园采集的炼药基础材料","italic":false,"color":"gray"}']}} 20
give @s minecraft:snowball{CustomModelData:2335,display:{Name:'{"text":"冰火灵液","italic":false,"color":"aqua"}',Lore:['{"text":"冰火两仪眼凝聚的炼药核心材料","italic":false,"color":"gray"}']}} 10
give @s minecraft:snowball{CustomModelData:2331,display:{Name:'{"text":"仙草·八角玄冰草","italic":false,"color":"aqua"}',Lore:['{"text":"首次炼化：永久护甲 +1","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2332,display:{Name:'{"text":"仙草·烈火杏娇疏","italic":false,"color":"red"}',Lore:['{"text":"首次炼化：永久攻击伤害 +0.5","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2333,display:{Name:'{"text":"仙草·水仙玉肌骨","italic":false,"color":"white"}',Lore:['{"text":"首次炼化：永久移动速度 +1.5%","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2334,display:{Name:'{"text":"仙草·望穿秋水露","italic":false,"color":"dark_aqua"}',Lore:['{"text":"首次炼化：永久最大生命 +1","italic":false,"color":"gray"}']}} 1
give @s minecraft:snowball{CustomModelData:2220,display:{Name:'{"text":"仙草·绮罗郁金香","italic":false,"color":"light_purple"}',Lore:['{"text":"首次炼化：永久最大生命 +0.5","italic":false,"color":"gray"}','{"text":"之后可作炼药珍材","italic":false,"color":"gray"}']}} 2
tellraw @s {"text":"已解锁唐门工坊全部内容（剧情阶段 5 + 满被动 + 满仙草图鉴 + 材料与金魂币）。","color":"gold","bold":false,"italic":false}
