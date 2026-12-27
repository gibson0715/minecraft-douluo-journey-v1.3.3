tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t7
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_t7_wave,distance=..50]
execute as @s at @s in douluo:seagod_realm run tp @s -95.5 -20.0 125.5 180.0 0
title @s title {"text":"第七考 · 拔出海神三叉戟","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第七岛 · 击破三波守坛威压 · 右键海神三叉戟亲手拔起","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第七考·拔出海神三叉戟】第七岛。祭坛上的海神三叉戟被守坛威压封锁——先击破三波守坛守卫，再走到祭坛前右键三叉戟，亲手将它拔起。","color":"aqua","italic":false}
function douluo:gameplay/seagod/t7_display
function douluo:gameplay/seagod/t7_wave
