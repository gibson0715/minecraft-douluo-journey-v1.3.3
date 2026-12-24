execute unless score @s dl_seagod matches 2 run return 0
advancement grant @s only douluo:gameplay/seagod/trial_2
scoreboard players add @s dl_seagod_affinity 5
scoreboard players set @s dl_seagod 3
scoreboard players add @s dl_gold 40
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 3
title @s title {"text":"环形封锁","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"穿越环形海 · 亲和力 +5%","color":"gold","italic":false}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.8 1.05
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.12 45
tellraw @s {"text":"◈ 海神九考·第2考「环形封锁」通过！海神亲和力 +5%（当前 10%）。","color":"aqua","bold":true,"italic":false}
