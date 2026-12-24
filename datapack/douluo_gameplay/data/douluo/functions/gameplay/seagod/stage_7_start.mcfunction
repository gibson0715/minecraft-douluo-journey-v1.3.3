tag @s add dl_sg_t7
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20 7.5 180 0
title @s title {"text":"第七考 · 拔出海神三叉戟","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"获得神器认可 · 取得海神三叉戟","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第七考·拔出海神三叉戟】海神祭坛上悬浮着陪伴海神一生的神器。靠近祭坛，点击按钮尝试拔起它——唯有获得神器认可者才能成功。","color":"aqua","italic":false}
tellraw @s [{"text":"[拔出海神三叉戟]","color":"aqua","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/seagod/trial7_pull"},"hoverEvent":{"action":"show_text","contents":{"text":"尝试拔起海神祭坛上的海神三叉戟","italic":false}}}]
