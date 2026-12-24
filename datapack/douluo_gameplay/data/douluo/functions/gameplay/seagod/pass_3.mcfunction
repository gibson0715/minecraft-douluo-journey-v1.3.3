execute unless score @s dl_seagod matches 3 run return 0
advancement grant @s only douluo:gameplay/seagod/trial_3
scoreboard players add @s dl_seagod_affinity 15
scoreboard players set @s dl_seagod 4
scoreboard players add @s dl_gold 50
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 4
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 1
title @s title {"text":"潮汐炼体","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"沉银柱冲刷 · 亲和力 +15%","color":"gold","italic":false}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.8 1.05
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.12 45
tellraw @s {"text":"◈ 海神九考·第3考「潮汐炼体」通过！海神亲和力 +15%（当前 25%）。","color":"aqua","bold":true,"italic":false}
