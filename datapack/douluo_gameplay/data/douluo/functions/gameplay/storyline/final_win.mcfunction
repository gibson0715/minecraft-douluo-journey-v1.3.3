tag @s remove dl_story_boss_fight
scoreboard players set @s dl_story 14
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss]
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_story_boss_model]
scoreboard players add @s dl_gold 50
give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 2
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8
title @s title {"text":"蚀魂化身已败","color":"gold","bold":true}
title @s subtitle {"text":"与影七对话，决定魂核的最终归属","color":"yellow"}
tellraw @s {"text":"===== 终章 · 腥红魂核 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"夜溟的身形在血雾中崩散，只留下一枚仍在搏动的腥红魂核。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"影七从暗处走出，目光落在魂核上：“这东西怎么处置，由你决定。但记住——每一个选择都会留下代价。”","color":"gray","bold":false,"italic":false}
tellraw @s {"text":"【获得】金魂币 50、魂环结晶 ×2","color":"yellow","bold":false,"italic":false}
function douluo:gameplay/storyline/final_menu
