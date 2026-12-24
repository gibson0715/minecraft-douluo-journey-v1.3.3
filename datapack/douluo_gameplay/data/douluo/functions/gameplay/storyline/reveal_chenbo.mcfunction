tellraw @s {"text":"===== 教皇殿 · 陈伯 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"陈伯放下扫帚，抬头看向教皇殿高处的阴影，像是早就料到你会来。","color":"white","bold":false,"italic":false}
tellraw @s {"text":"“三年前，教皇殿内务府暗中启动蚀魂计划：以七宝药庐的凝魂露为引，抽取平民魂师的先天魂力，再卖给武魂殿高层续接魂环。名单本是用来清除知情者的。”","color":"gray","bold":false,"italic":false}
tellraw @s {"text":"“如今，那颗杂糅了无数魂力的‘腥红魂核’已经成了气候。它的化身‘夜溟’藏在杀戮之都黑市深处。”","color":"gray","bold":false,"italic":false}
tellraw @s {"text":"“我一个扫地的，能给你的只有这些真相。接下来怎么走，得你自己选。”","color":"white","bold":false,"italic":false}
tag @s add dl_story_chenbo_heard
scoreboard players set @s dl_story 11
title @s actionbar {"text":"真相已明 · 选择你的道路","color":"gold"}
function douluo:gameplay/storyline/choice_path_menu
