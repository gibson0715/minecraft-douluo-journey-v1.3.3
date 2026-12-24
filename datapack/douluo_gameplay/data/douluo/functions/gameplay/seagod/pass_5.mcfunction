execute unless score @s dl_seagod matches 5 run return 0
advancement grant @s only douluo:gameplay/seagod/trial_5
scoreboard players add @s dl_seagod_affinity 15
scoreboard players set @s dl_seagod 6
scoreboard players add @s dl_gold 100
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 10
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 4
title @s title {"text":"挑战圣柱守护者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"连败七圣柱 · 亲和力 +15%","color":"gold","italic":false}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.8 1.05
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.12 45
tellraw @s {"text":"◈ 海神九考·第5考「挑战圣柱守护者」通过！海神亲和力 +15%（当前 50%）。","color":"aqua","bold":true,"italic":false}
