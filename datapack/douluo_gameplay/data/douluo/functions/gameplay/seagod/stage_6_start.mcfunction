tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t6
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_seagod_p 0
execute in douluo:seagod_realm run kill @e[type=!minecraft:player,tag=dl_sg_bosai,distance=..50]
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20.0 160.5 180.0 0
function douluo:gameplay/seagod/stage_6_boss
title @s title {"text":"第六考 · 坚持一炷香","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第六岛 · 在波塞西投影攻击下存活 60 秒 · 躲避潮线","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第六考·坚持一炷香】第六岛。海神斗罗波塞西的投影降临！撑过 60 秒（一炷香）即可通过；留意海神潮线的预警，及时横移避开，离场需重新计时。","color":"aqua","italic":false}
