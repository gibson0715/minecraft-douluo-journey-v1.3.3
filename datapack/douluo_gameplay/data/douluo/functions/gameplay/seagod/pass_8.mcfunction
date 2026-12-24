execute unless score @s dl_seagod matches 8 run return 0
advancement grant @s only douluo:gameplay/seagod/trial_8
scoreboard players add @s dl_seagod_affinity 30
scoreboard players set @s dl_seagod 9
scoreboard players add @s dl_gold 150
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 12
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 4
title @s title {"text":"九环·全魂骨·复活陪伴者","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"小舞尽复 · 亲和力 +30%","color":"gold","italic":false}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.8 1.05
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.12 45
tellraw @s {"text":"◈ 海神九考·第8考「九环·全魂骨·复活陪伴者」通过！海神亲和力 +30%（当前 115%）。","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"复活吧，我的爱人","color":"light_purple","bold":true,"italic":false}
tellraw @s {"text":"海神之光中，小舞的虚影重新凝实。她睁开眼睛，轻声唤你：“三哥。”——第八考，通过。","color":"light_purple","italic":false}
tag @s remove dl_sg_t8_wait
tag @s remove dl_sg_t8_ready
tag @s remove dl_sg_t8_spawned
