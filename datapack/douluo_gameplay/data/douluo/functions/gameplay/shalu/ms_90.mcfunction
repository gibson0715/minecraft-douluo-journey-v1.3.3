tag @s add dl_ms_90
advancement grant @s only douluo:gameplay/shalu/win_90
scoreboard players add @s dl_gold 360
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 16
give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可融合为魂骨匣（随机开出百年~百万年魂骨）","italic":false,"color":"gray"}']}} 5
tellraw @s {"text":"【百胜之路】达成里程碑「九十胜」：奖励 360 金魂币、16 魂环结晶、5 魂骨碎片。","italic":false,"color":"gold","bold":true}
title @s actionbar {"text":"★ 百胜里程碑 · 九十胜（奖励已发放）","color":"gold"}
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.9 1.1
