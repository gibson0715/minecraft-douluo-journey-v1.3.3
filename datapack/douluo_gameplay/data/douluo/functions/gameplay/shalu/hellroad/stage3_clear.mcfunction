tag @s remove dl_hr_active
scoreboard players set @s dl_hr_stage 0
tag @s add dl_hellroad_clear
advancement grant @s only douluo:gameplay/shalu/hellroad_clear
scoreboard players add @s dl_gold 150
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 8
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可融合为魂骨匣（随机开出百年~百万年魂骨）","italic":false,"color":"gray"}']}} 3
title @s title {"text":"地 狱 路 · 通关","color":"gold","bold":true}
title @s subtitle {"text":"“你活着走完了地狱路。”——唐晨","color":"dark_red","italic":true}
title @s times 10 60 20
tellraw @s {"text":"【地狱路】三段拦路恶灵尽数伏诛！奖励：150 金魂币、8 魂环结晶、3 魂骨碎片。","color":"gold","bold":true}
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.9
particle minecraft:dust 0.8 0.1 0.1 1.4 ~ ~1 ~ 2 2 2 0.1 80
# v132：卸载地狱路三处临时强加载区块
execute in douluo:slaughter_city run forceload remove 0 -430 0 -430
execute in douluo:slaughter_city run forceload remove 0 -730 0 -730
execute in douluo:slaughter_city run forceload remove 0 -1010 0 -1010
