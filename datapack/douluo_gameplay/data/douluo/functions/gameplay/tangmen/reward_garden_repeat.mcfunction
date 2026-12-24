scoreboard players add @s dl_gold 50
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚的结晶，锻造与炼药的高级材料","italic":false,"color":"gray"}']}} 4
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可在唐门工坊锻造为百年魂骨匣","italic":false,"color":"gray"}']}} 2
give @s minecraft:snowball{CustomModelData:2335,display:{Name:'{"text":"冰火灵液","italic":false,"color":"aqua"}',Lore:['{"text":"冰火两仪眼凝聚的炼药核心材料","italic":false,"color":"gray"}']}} 2
give @s minecraft:snowball{CustomModelData:2330,display:{Name:'{"text":"普通药草","italic":false,"color":"green"}',Lore:['{"text":"冰火两仪眼药园采集的炼药基础材料","italic":false,"color":"gray"}']}} 3
playsound douluo:true_body master @s ~ ~ ~ 0.6 1.25
tellraw @s {"text":"◈ 再次击败药园守护兽：获得 50 金魂币、4 魂环结晶、2 魂骨碎片、冰火灵液 ×2、普通药草 ×3。","color":"gold","bold":true,"italic":false}
