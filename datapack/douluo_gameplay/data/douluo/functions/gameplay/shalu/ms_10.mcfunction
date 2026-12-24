tag @s add dl_ms_10
advancement grant @s only douluo:gameplay/shalu/win_10
scoreboard players add @s dl_gold 60
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 4
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可融合为魂骨匣（随机开出百年~百万年魂骨）","italic":false,"color":"gray"}']}} 1
tellraw @s {"text":"【百胜之路】达成里程碑「十胜」：奖励 60 金魂币、4 魂环结晶、1 魂骨碎片。","italic":false,"color":"gold","bold":true}
title @s actionbar {"text":"★ 百胜里程碑 · 十胜（奖励已发放）","color":"gold"}
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.9 1.1
