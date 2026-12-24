tag @s add dl_hundred
tag @s add dl_killing_domain
advancement grant @s only douluo:gameplay/shalu/hundred
scoreboard players add @s dl_gold 200
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 10
playsound douluo:true_body master @a ~ ~ ~ 1.0 0.8
title @s title {"text":"百 胜 · 杀 神","color":"dark_red","bold":true,"italic":false}
title @s subtitle {"text":"杀神领域已觉醒 · 唐晨的试炼已开启","color":"gold","italic":false}
title @s times 10 60 20
particle minecraft:dust 0.55 0.02 0.02 1.2 ~ ~1 ~ 2 2 2 0.05 80
tellraw @s {"text":"你在杀戮之都达成百胜，获得 ","color":"gold","italic":false}
tellraw @s {"text":"杀神","color":"dark_red","bold":true,"italic":false}
tellraw @s {"text":" 称号、杀神领域（12 格内敌人虚弱+缓慢，自身力量+速度）与挑战杀戮之王·唐晨的资格！","color":"gold","italic":false}
playsound douluo:shalu_ambient master @s ~ ~ ~ 1.1 0.6
tellraw @s {"text":"【唐晨的传音】“……百胜。有点意思——来杀神祭坛（0,18,-1250），让我看看你配不配接过杀神之名。”","color":"dark_red","italic":true}
