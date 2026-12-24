tag @s add dl_ms_1
advancement grant @s only douluo:gameplay/shalu/win_1
scoreboard players add @s dl_gold 20
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 2
tellraw @s {"text":"【百胜之路】达成里程碑「首胜」：奖励 20 金魂币、2 魂环结晶。","italic":false,"color":"gold","bold":true}
title @s actionbar {"text":"★ 百胜里程碑 · 首胜（奖励已发放）","color":"gold"}
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.9 1.1
